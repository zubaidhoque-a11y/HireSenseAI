import api from "./api.ts"
import type { User, UserUpdateInput } from "../types"

export const userService = {
  getProfile: async (): Promise<User> => {
    const response = await api.get<User>("/users/me")
    return response.data
  },

  updateProfile: async (input: UserUpdateInput): Promise<User> => {
    const response = await api.patch<User>("/users/me", input)
    return response.data
  },
}
