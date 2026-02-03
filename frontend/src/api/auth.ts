import request from './request'
import type { LoginRequest, RegisterRequest, LoginResponse, RegisterResponse } from '@/types/auth'

export const login = (data: LoginRequest) => {
  return request.post<LoginResponse>('/auth/login', data)
}

export const register = (data: RegisterRequest) => {
  return request.post<RegisterResponse>('/auth/register', data)
}

