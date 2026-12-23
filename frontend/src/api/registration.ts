import { apiRequest } from './client'

import { UserSchema } from '../types/auth'

import type { LoginCredentials, User } from '../types/auth'


export async function registerUser(
    credentials: LoginCredentials
): Promise<User> {

    const data = await apiRequest('/auth/register', {

        method: 'POST',

        headers: {
            'Content-Type': 'application/json'
        },

        body: JSON.stringify(credentials)
    })

    return UserSchema.parse(data)
}
