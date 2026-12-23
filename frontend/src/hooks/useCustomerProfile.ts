import { useQuery } from '@tanstack/react-query'

import { useAuth } from './useAuth'

import { ApiError } from '../api/client'

import {
    CustomerProfileSchema
} from '../types/registration'


export function useCustomerProfile() {

    const { user, request } = useAuth()

    return useQuery({

        queryKey: [
            'customer-profile',
            user?.id
        ],

        enabled: Boolean(user),

        queryFn: async ({ signal }) => {

            try {

                const data = await request(
                    '/profile/me',
                    { signal }
                )

                return CustomerProfileSchema.parse(data)

            } catch (error) {

                if (
                    error instanceof ApiError &&
                    error.status === 403 &&
                    error.detail === 'Customer profile required'
                ) {

                    return null
                }

                throw error
            }
        },

        staleTime: 30_000,

        retry: false
    })
}
