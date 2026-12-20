
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = 'http://127.0.0.1:8000';

export const options = {
    stages: [
        { duration: '30s', target: 10 },
        { duration: '1m', target: 20 },
        { duration: '30s', target: 0 },
    ],
    thresholds: {
        http_req_failed: ['rate<0.01'],
        http_req_duration: ['p(95)<500'],
    },
};

// Warm Redis before the virtual users start.
export function setup() {
    const response = http.get(
        `${BASE_URL}/borrowers/1/2`
    );

    if (response.status !== 200) {
        throw new Error('Could not warm borrower cache');
    }

    // Verify the next request uses Redis.
    const cachedResponse = http.get(
        `${BASE_URL}/borrowers/1/2`
    );

    if (
        cachedResponse.status !== 200 ||
        !cachedResponse.body.includes('"source":"cache"')
    ) {
        throw new Error('Redis cache warm-up verification failed');
    }
}

export default function () {
    const response = http.get(
        `${BASE_URL}/borrowers/1/2`
    );

    check(response, {
    'status is 200': (r) => r.status === 200,
    'response contains borrower': (r) =>
        r.body.includes('Rahul Patel'),
});

    sleep(1);
}
