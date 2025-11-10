import axios from 'axios'
import { useAuthStore } from '@/stores/authStore'
import { dev } from '@/lib/dev';

const client = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request Interceptor: 모든 요청에 accessToken 자동 추가
client.interceptors.request.use(
  (config) => {
    const { accessToken } = useAuthStore.getState();
    
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response Interceptor: 403 에러 시 토큰 갱신
client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    
    if (error.response?.status === 403 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const { refreshToken, updateAccessToken, logout } = useAuthStore.getState();

        if (!refreshToken) {
          logout();
          globalThis.location.href = '/login';
          dev.log('Refresh token is not found');
        }

        const response = await axios.post(
          `${import.meta.env.VITE_API_BASE_URL}/auth/refresh`,
          { refresh_token: refreshToken }
        );

        const { access_token: newAccessToken } = response.data?.data ?? {};

        if (!newAccessToken) {
          dev.log('새로운 access token을 발급받지 못했습니다.');
          throw new Error('새로운 access token을 발급받지 못했습니다.');
        }

        updateAccessToken(newAccessToken);

        originalRequest.headers.Authorization = `Bearer ${newAccessToken}`;
        return client(originalRequest);
      } catch (refreshError) {
        useAuthStore.getState().logout();
        globalThis.location.href = '/login';
        throw refreshError;
      }
    }

    throw error;
  }
);

export default client;