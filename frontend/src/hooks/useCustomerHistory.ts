import { useQuery } from '@tanstack/react-query'

import { useAuth } from './useAuth'

import {
    OrderPageSchema,
    TicketPageSchema
} from '../types/history'

import type {
    HistoryKind,
    HistoryParameters
} from '../types/history'


export function useCustomerHistory(

    kind: HistoryKind,

    parameters: HistoryParameters

) {

    const { user, request } = useAuth()


    return useQuery({

        queryKey: [

            'customer-history',

            user?.id,

            kind,

            parameters
        ],

        enabled: Boolean(user),

        queryFn: async ({ signal }) => {

            const search = new URLSearchParams({

                limit: String(parameters.limit),

                offset: String(parameters.offset)
            })


            if (parameters.q.trim()) {

                search.set(
                    'q',
                    parameters.q.trim()
                )
            }


            if (parameters.status) {

                search.set(
                    'status',
                    parameters.status
                )
            }


            const data = await request(

                `/profile/${kind}?${search.toString()}`,

                { signal }
            )


            if (kind === 'orders') {

                return OrderPageSchema.parse(data)
            }


            return TicketPageSchema.parse(data)
        },

        staleTime: 30_000,

        retry: false
    })
}
