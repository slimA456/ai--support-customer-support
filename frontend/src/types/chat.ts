import { z } from 'zod'


export const PendingApprovalSchema = z.object({

    approval_id: z.string().uuid(),

    order_id: z.number().int().positive(),

    complaint: z.string().min(1).max(2000),

    status: z.literal('pending'),

    confirmation_required: z.literal(true)
})


export const ChatResponseSchema = z.object({

    conversation_id: z.string().uuid(),

    customer_message: z.string(),

    response: z.string().min(1),

    pending_approval: PendingApprovalSchema.nullable()
})


export type PendingApproval =
    z.infer<typeof PendingApprovalSchema>


export type ChatResponse =
    z.infer<typeof ChatResponseSchema>


export interface ChatRequest {

    message: string

    conversation_id: string | null
}


export type ChatMessage =

    | {
        id: string
        role: 'user'
        content: string
    }

    | {
        id: string
        role: 'assistant'
        content: string
        pendingApproval: PendingApproval | null
    }
