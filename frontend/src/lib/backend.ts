import axios from 'axios';

const apiClient = axios.create({
    baseURL: process.env.API_URL, // URL base desde .env
    headers: {
        'X-TOKEN': process.env.X_TOKEN || '', // Token desde .env
    },
});

// Interceptor para agregar el token de la sesión de Next.js
apiClient.interceptors.request.use((config) => {
    console.log('Interceptando la solicitud:', config);
    return config;
});

apiClient.request

export const apiBackend = {
    request: apiClient.request
};
