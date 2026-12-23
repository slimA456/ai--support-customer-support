import { createContext } from 'react'

import type {
    User,
    LoginCredentials
} from '../../types/auth'


export interface AuthContextValue {

    user: User | null

    signIn: (
        credentials: LoginCredentials
    ) => Promise<void>

    signOut: () => void

    request: (
        path: `/${string}`,
        options?: RequestInit
    ) => Promise<unknown>
}


export const AuthContext =
    createContext<AuthContextValue | null>(null)
