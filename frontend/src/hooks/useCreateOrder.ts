import {
    useMutation,
    useQueryClient
} from '@tanstack/react-query'

import { useAuth } from './useAuth'

import { OrderSchema } from '../types/history'


interface CreateOrderInput {

    customer_id: number

    product_name: string
}


export function useCreateOrder() {

    const { user, request } = useAuth()

    const queryClient = useQueryClient()


    return useMutation({

        mutationFn: async (
            input: CreateOrderInput
        ) => {

            const productName =
                input.product_name.trim()

            if (
                !Number.isSafeInteger(input.customer_id) ||
                input.customer_id <= 0
            ) {

                throw new Error('Invalid customer ID')
            }

            if (
                productName.length < 1 ||
                productName.length > 150
            ) {

                throw new Error(
                    'Product name must contain 1–150 characters'
                )
            }


            const data = await request(

                '/orders',

                {
                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify({

                        customer_id: input.customer_id,

                        product_name: productName
                    })
                }
            )

            return OrderSchema.parse(data)
        },


        onSuccess: async () => {

            await queryClient.invalidateQueries({

                queryKey: [

                    'customer-history',

                    user?.id,

                    'orders'
                ]
            })
        },

        retry: false
    })
}