import axios from 'axios';
import { getSession } from 'next-auth/react'; // Importar getSession para obtener la sesión

const apiClient = axios.create({
    baseURL: '/api/v1', // URL base desde .env
});
apiClient.interceptors.request.use(async (config) => {
    const session = await getSession(); // Obtener la sesión de Next.js
    if (session?.user?.jwt) {
        config.headers = {
            ...config.headers,
            Authorization: `Bearer ${session.user?.jwt}`, // Agregar el token de la sesión al encabezado
        };
    }
    return config;
});

export const apiFrontend = {
    get: <T>(url: string, config = {}) => apiClient.get<T>(url, config),
    post: (url: string, data: any, config = {}) => apiClient.post(url, data, config),
    put: (url: string, data: any, config = {}) => apiClient.put(url, data, config),
    patch: <T>(url: string, data: any, config = {}) => apiClient.patch<T>(url, data, config),
    delete: (url: string, config = {}) => apiClient.delete(url, config),
};
