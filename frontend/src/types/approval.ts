import { z } from 'zod'


export interface ApprovalRequest {

    conversation_id: string

    approval_id: string

    approved: boolean
}


export const ApprovalResponseSchema =
    z.discriminatedUnion('status', [

        z.object({

            status: z.literal('completed'),

            ticket_id: z.number().int().positive(),

            ticket_created: z.boolean().optional()
        }),

        z.object({

            status: z.literal('rejected'),

            ticket_id: z.null().optional(),

            ticket_created: z.literal(false).optional()
        })
    ])


export type ApprovalResponse =
    z.infer<typeof ApprovalResponseSchema>
