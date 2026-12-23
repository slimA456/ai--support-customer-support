import {
    useRef,
    useState
} from 'react'

import { useMutation, useQueryClient } from '@tanstack/react-query'

import { useAuth } from './useAuth'

import { ApiError } from '../api/client'

import {
    ApprovalResponseSchema
} from '../types/approval'

import type {
    ApprovalRequest
} from '../types/approval'


export function useApproval(
    conversationId: string,
    approvalId: string
) {

    const { request, user } = useAuth()

    const queryClient = useQueryClient()

    const submitting = useRef(false)

    const decisionRef = useRef<boolean | null>(null)

    const [attemptedDecision, setAttemptedDecision] =
        useState<boolean | null>(null)


    const mutation = useMutation({

        mutationFn: async (payload: ApprovalRequest) => {

            const data = await request(
                '/approvals/confirm',
                {

                    method: 'POST',

                    headers: {
                        'Content-Type': 'application/json'
                    },

                    body: JSON.stringify(payload)
                }
            )

            return ApprovalResponseSchema.parse(data)
        },

        onSuccess: result => {

            if (result.status === 'completed') {

                void queryClient.invalidateQueries({

                    queryKey: [
                        'customer-history',
                        user?.id,
                        'tickets'
                    ]
                })
            }
        },

        retry: false,

        gcTime: 0
    })


    const isExpired = (
        mutation.isError &&
        mutation.error instanceof ApiError &&
        mutation.error.status === 410
    )


    async function submitDecision(approved: boolean) {

        if (
            submitting.current ||
            mutation.isSuccess ||
            isExpired
        ) {

            return
        }

        if (
            decisionRef.current !== null &&
            decisionRef.current !== approved
        ) {

            return
        }

        submitting.current = true

        decisionRef.current = approved

        setAttemptedDecision(approved)

        try {

            await mutation.mutateAsync({

                conversation_id: conversationId,

                approval_id: approvalId,

                approved
            })

        } catch {

            // TanStack Query retains the error.

        } finally {

            submitting.current = false
        }
    }


    let error: string | null = null


    if (mutation.isError && !isExpired) {

        if (
            mutation.error instanceof ApiError &&
            mutation.error.status === 404
        ) {

            error = 'This approval request is no longer available.'

        } else if (
            mutation.error instanceof ApiError &&
            mutation.error.status === 401
        ) {

            error = 'Your session has expired. Please sign in again.'

        } else {

            error = 'Unable to confirm the outcome. Retry the same decision to check its result.'
        }
    }


    return {

        result: mutation.data,

        isExpired,

        isSubmitting: mutation.isPending,

        attemptedDecision,

        error,

        submitDecision
    }
}
