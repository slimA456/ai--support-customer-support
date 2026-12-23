import { z } from 'zod'


export const UserSchema = z.object({

    id: z.number().int().positive(),
    email: z.string(),
    role: z.string()
})


export const TokenSchema = z.object({

    access_token: z.string().min(1),
    token_type: z.literal('bearer')
})


export type User = z.infer<typeof UserSchema>

export type TokenResponse = z.infer<typeof TokenSchema>


export interface LoginCredentials {

    email: string
    password: string
}
