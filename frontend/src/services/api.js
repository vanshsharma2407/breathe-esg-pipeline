import axios from 'axios';

const API_URL = 'http://127.0.0.1:8000/api/';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

export const getRecords = async (status = null) => {
    const url = status ? `records/?status=${status}` : 'records/';
    const response = await api.get(url);
    return response.data;
};

export const reviewRecord = async (id, status) => {
    const response = await api.patch(`records/${id}/review/`, { status });
    return response.data;
};

export default api;