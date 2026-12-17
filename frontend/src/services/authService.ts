import api from "./api.ts"
import type {
  LoginCredentials,
  RegisterInput,
  AuthResponse,
  TokenResponse,
} from "../types"

export const authService = {
  login: async (credentials: LoginCredentials): Promise<TokenResponse> => {
    const response = await api.post<TokenResponse>("/auth/login", credentials)
    return response.data
  },

  register: async (input: RegisterInput): Promise<AuthResponse> => {
    const response = await api.post<AuthResponse>("/auth/register", input)
    return response.data
  },

  me: async (): Promise<AuthResponse> => {
    const response = await api.get<AuthResponse>("/auth/me")
    return response.data
  },
}
