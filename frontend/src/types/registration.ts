import { z } from 'zod'


export const RegistrationSchema = z.object({

    email: z.string()
        .trim()
        .email('Enter a valid email address')
        .max(150),

    password: z.string()
        .min(12, 'Password must contain at least 12 characters')
        .max(128),

    confirmPassword: z.string()

}).refine(
    data => data.password === data.confirmPassword,
    {
        message: 'Passwords do not match',
        path: ['confirmPassword']
    }
)


export type RegistrationValues =
    z.infer<typeof RegistrationSchema>


export const ProfileFormSchema = z.object({

    name: z.string()
        .trim()
        .min(1, 'Your name is required')
        .max(100, 'Name is too long')
})


export type ProfileValues =
    z.infer<typeof ProfileFormSchema>


export const CustomerProfileSchema = z.object({

    customer_id: z.number().int().positive(),
    name: z.string(),
    email: z.string()
})


export type CustomerProfile =
    z.infer<typeof CustomerProfileSchema>
