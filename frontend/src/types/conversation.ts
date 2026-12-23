import { z } from 'zod'


export const ConversationSummarySchema = z.object({

    conversation_id: z.string().uuid(),

    created_at: z.string(),

    last_message_at: z.string()
})


export const ConversationListSchema = z.object({

    items: z.array(ConversationSummarySchema),

    limit: z.number().int().positive(),

    offset: z.number().int().nonnegative(),

    has_more: z.boolean()
})


export const StoredMessageSchema = z.object({

    id: z.number().int().positive(),

    role: z.enum(['user', 'assistant']),

    content: z.string(),

    created_at: z.string()
})


export const MessageHistorySchema = z.object({

    conversation_id: z.string().uuid(),

    items: z.array(StoredMessageSchema),

    has_more: z.boolean(),

    next_before_id: z.number().int().positive().nullable()
})


export const ApprovalHistoryItemSchema = z.object({

    approval_id: z.string().uuid(),

    order_id: z.number().int().positive(),

    complaint: z.string(),

    status: z.enum([
        'pending',
        'completed',
        'rejected',
        'expired'
    ]),

    ticket_id: z.number().int().positive().nullable(),

    created_at: z.string(),

    expires_at: z.string()
})


export const ApprovalHistorySchema = z.object({

    items: z.array(ApprovalHistoryItemSchema),

    has_more: z.boolean(),

    limit: z.number().int().positive(),

    offset: z.number().int().nonnegative()
})


export type ConversationSummary =
    z.infer<typeof ConversationSummarySchema>


export type StoredMessage =
    z.infer<typeof StoredMessageSchema>


export type MessageHistory =
    z.infer<typeof MessageHistorySchema>


export type ApprovalHistoryItem =
    z.infer<typeof ApprovalHistoryItemSchema>


export type ApprovalHistory =
    z.infer<typeof ApprovalHistorySchema>
