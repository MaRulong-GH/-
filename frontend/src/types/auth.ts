export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  nickname?: string
  password: string
  email?: string
  phone: string
  latitude?: number
  longitude?: number
  address?: string
}

export interface UserInfo {
  userId: number
  username: string
  email?: string
  role?: string  // 主角色（兼容旧接口）
  roles?: string[]  // 所有角色
}

export interface LoginResponse {
  token: string
  userInfo: UserInfo
}

export interface RegisterResponse {
  userId: number
  username: string
  token: string
}

