import axios from 'axios';

// Server only: the browser never sees X_TOKEN
const apiClient = axios.create({
    baseURL: process.env.API_URL,
    headers: {
        'X-TOKEN': process.env.X_TOKEN || '',
    },
});

export const apiBackend = {
    request: apiClient.request
};
