import { apiRequest } from './client'

import {
    UserSchema,
    TokenSchema
} from '../types/auth'

import type {
    User,
    TokenResponse,
    LoginCredentials
} from '../types/auth'


export async function loginUser(
    credentials: LoginCredentials,
    signal?: AbortSignal
): Promise<TokenResponse> {

    const data = await apiRequest('/auth/login', {

        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify(credentials),

        signal
    })

    return TokenSchema.parse(data)
}


export async function authenticatedRequest(
    path: `/${string}`,
    token: string,
    options: RequestInit = {}
): Promise<unknown> {

    const headers = new Headers(
        options.headers
    )

    headers.set(
        'Authorization',
        `Bearer ${token}`
    )

    return apiRequest(path, {
        ...options,
        headers
    })
}


export async function getCurrentUser(
    token: string,
    signal?: AbortSignal
): Promise<User> {

    const data = await authenticatedRequest(
        '/auth/me',
        token,
        { signal }
    )

    return UserSchema.parse(data)
}
