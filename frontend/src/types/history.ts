import { z } from 'zod'


export const OrderSchema = z.object({

    id: z.number().int().positive(),

    customer_id: z.number().int().positive(),

    product_name: z.string(),

    status: z.string()
})


export const TicketSchema = z.object({

    id: z.number().int().positive(),

    order_id: z.number().int().positive(),

    complaint: z.string(),

    status: z.string()
})


const PageMetadataSchema = z.object({

    limit: z.number().int().positive(),

    offset: z.number().int().nonnegative(),

    has_more: z.boolean()
})


export const OrderPageSchema =
    PageMetadataSchema.extend({

        items: z.array(OrderSchema)
    })


export const TicketPageSchema =
    PageMetadataSchema.extend({

        items: z.array(TicketSchema)
    })


export type Order = z.infer<typeof OrderSchema>

export type Ticket = z.infer<typeof TicketSchema>


export type HistoryKind = 'orders' | 'tickets'


export interface HistoryPage<T> {

    items: T[]

    limit: number

    offset: number

    has_more: boolean
}


export interface HistoryParameters {

    limit: number

    offset: number

    q: string

    status: string
}
