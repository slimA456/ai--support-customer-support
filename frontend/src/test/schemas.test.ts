import {
    describe,
    expect,
    it
} from 'vitest'

import {
    OrderPageSchema
} from '../types/history'

import {
    ChatResponseSchema
} from '../types/chat'

import {
    ApprovalResponseSchema
} from '../types/approval'

import {
    RegistrationSchema
} from '../types/registration'


describe('Order response validation', () => {

    it('accepts a valid paginated order response', () => {

        const result = OrderPageSchema.safeParse({

            items: [

                {
                    id: 5,
                    customer_id: 2,
                    product_name: 'Laptop',
                    status: 'delivered'
                }
            ],

            limit: 20,

            offset: 0,

            has_more: false
        })

        expect(result.success).toBe(true)
    })


    it('rejects an invalid order ID', () => {

        const result = OrderPageSchema.safeParse({

            items: [

                {
                    id: -1,
                    customer_id: 2,
                    product_name: 'Laptop',
                    status: 'delivered'
                }
            ],

            limit: 20,

            offset: 0,

            has_more: false
        })

        expect(result.success).toBe(false)
    })
})


describe('Chat response validation', () => {

    it('accepts a valid AI response', () => {

        const result = ChatResponseSchema.safeParse({

            conversation_id:
                'd431c489-efc1-4d4d-bc62-19cd9873fb20',

            customer_message: 'Hello',

            response: 'How can I help you?',

            pending_approval: null
        })

        expect(result.success).toBe(true)
    })


    it('rejects an invalid conversation ID', () => {

        const result = ChatResponseSchema.safeParse({

            conversation_id: 'invalid-id',

            customer_message: 'Hello',

            response: 'How can I help you?',

            pending_approval: null
        })

        expect(result.success).toBe(false)
    })
})


describe('Approval response validation', () => {

    it('accepts a completed approval', () => {

        const result = ApprovalResponseSchema.safeParse({

            status: 'completed',

            ticket_id: 10,

            ticket_created: true
        })

        expect(result.success).toBe(true)
    })


    it('rejects a completed approval without a ticket ID', () => {

        const result = ApprovalResponseSchema.safeParse({

            status: 'completed'
        })

        expect(result.success).toBe(false)
    })


    it('rejects a rejected approval containing a ticket ID', () => {

        const result = ApprovalResponseSchema.safeParse({

            status: 'rejected',

            ticket_id: 10
        })

        expect(result.success).toBe(false)
    })
})


describe('Registration validation', () => {

    it('rejects mismatched passwords', () => {

        const result = RegistrationSchema.safeParse({

            email: 'customer@example.com',

            password: 'TestPassword123!',

            confirmPassword: 'DifferentPassword123!'
        })

        expect(result.success).toBe(false)
    })
})
