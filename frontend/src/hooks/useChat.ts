import {
    useEffect,
    useRef,
    useState
} from 'react'

import { useMutation } from '@tanstack/react-query'

import { useAuth } from './useAuth'

import { ApiError } from '../api/client'

import { ChatResponseSchema } from '../types/chat'

import type {
    ChatMessage,
    ChatRequest
} from '../types/chat'

import {
    ConversationListSchema,
    MessageHistorySchema,
    ApprovalHistorySchema
} from '../types/conversation'

import type {
    ConversationSummary,
    StoredMessage,
    ApprovalHistoryItem
} from '../types/conversation'


type AuthenticatedRequest =
    ReturnType<typeof useAuth>['request']


function toChatMessage(
    message: StoredMessage
): ChatMessage {

    if (message.role === 'user') {

        return {
            id: `stored-${message.id}`,
            role: 'user',
            content: message.content
        }
    }

    return {
        id: `stored-${message.id}`,
        role: 'assistant',
        content: message.content,
        pendingApproval: null
    }
}


async function fetchConversation(
    request: AuthenticatedRequest,
    id: string,
    signal: AbortSignal
) {

    const [messages, approvals] = await Promise.all([

        request(
            `/conversations/${id}/messages?limit=50`,
            { signal }
        ),

        request(
            `/conversations/${id}/approvals?limit=20`,
            { signal }
        )
    ])

    return {
        messages: MessageHistorySchema.parse(messages),
        approvals: ApprovalHistorySchema.parse(approvals)
    }
}


export function useChat() {

    const { request, user } = useAuth()

    const userId = user?.id

    const requestRef = useRef(request)

    useEffect(() => {

        requestRef.current = request

    }, [request])


    const [messages, setMessages] =
        useState<ChatMessage[]>([])

    const [conversationId, setConversationId] =
        useState<string | null>(null)

    const [conversations, setConversations] =
        useState<ConversationSummary[]>([])

    const [approvals, setApprovals] =
        useState<ApprovalHistoryItem[]>([])

    const [nextBeforeId, setNextBeforeId] =
        useState<number | null>(null)

    const [hasMoreConversations, setHasMoreConversations] =
        useState(false)

    const [hasMoreApprovals, setHasMoreApprovals] =
        useState(false)

    const [conversationOffset, setConversationOffset] =
        useState(0)

    const [approvalOffset, setApprovalOffset] =
        useState(0)

    const [error, setError] =
        useState<string | null>(null)

    const [historyError, setHistoryError] =
        useState<string | null>(null)

    const [isLoadingHistory, setIsLoadingHistory] =
        useState(true)

    const [historyReady, setHistoryReady] =
        useState(false)

    const [restoreAttempt, setRestoreAttempt] =
        useState(0)


    const activeRequest =
        useRef<AbortController | null>(null)

    const historyRequest =
        useRef<AbortController | null>(null)


    // AUTOMATIC CONVERSATION RESTORATION

    useEffect(() => {

        const controller = new AbortController()

        historyRequest.current = controller



        async function restoreLatestConversation() {

            try {

                if (userId == null) {

                    return
                }

                const data = await requestRef.current(
                    '/conversations?limit=20&offset=0',
                    { signal: controller.signal }
                )

                const result =
                    ConversationListSchema.parse(data)

                if (controller.signal.aborted) {

                    return
                }

                setConversations(result.items)

                setConversationOffset(
                    result.items.length
                )

                setHasMoreConversations(
                    result.has_more
                )


                const latest = result.items[0]

                if (latest) {

                    const history =
                        await fetchConversation(

                            requestRef.current,

                            latest.conversation_id,

                            controller.signal
                        )

                    if (controller.signal.aborted) {

                        return
                    }

                    setConversationId(
                        latest.conversation_id
                    )

                    setMessages(
                        history.messages.items.map(
                            toChatMessage
                        )
                    )

                    setNextBeforeId(
                        history.messages.next_before_id
                    )

                    setApprovals(
                        history.approvals.items
                    )

                    setApprovalOffset(
                        history.approvals.items.length
                    )

                    setHasMoreApprovals(
                        history.approvals.has_more
                    )
                }

                setHistoryReady(true)

            } catch {

                if (!controller.signal.aborted) {

                    setHistoryError(
                        'Unable to restore your conversations. Please try again.'
                    )
                }

            } finally {

                if (historyRequest.current === controller) {

                    historyRequest.current = null

                    if (!controller.signal.aborted) {

                        setIsLoadingHistory(false)
                    }
                }
            }
        }

        void restoreLatestConversation()

        return () => {

            controller.abort()

            historyRequest.current?.abort()

            activeRequest.current?.abort()
        }

    }, [userId, restoreAttempt])


    // CHAT REQUEST

    const mutation = useMutation({

        mutationFn: async (
            payload: ChatRequest & {
                signal: AbortSignal
            }
        ) => {

            const data = await request('/chat', {

                method: 'POST',

                signal: payload.signal,

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify({

                    message: payload.message,

                    conversation_id:
                        payload.conversation_id
                })
            })

            return ChatResponseSchema.parse(data)
        },

        retry: false,

        gcTime: 0
    })


    async function sendMessage(
        message: string
    ): Promise<boolean> {

        if (
            activeRequest.current ||
            historyRequest.current ||
            !historyReady ||
            !message.trim()
        ) {

            return false
        }

        const controller = new AbortController()

        activeRequest.current = controller

        setError(null)

        try {

            const result =
                await mutation.mutateAsync({

                    message,

                    conversation_id: conversationId,

                    signal: controller.signal
                })

            if (controller.signal.aborted) {

                return false
            }

            setConversationId(
                result.conversation_id
            )

            setMessages(previous => [

                ...previous,

                {
                    id: crypto.randomUUID(),
                    role: 'user',
                    content: result.customer_message
                },

                {
                    id: crypto.randomUUID(),
                    role: 'assistant',
                    content: result.response,
                    pendingApproval:
                        result.pending_approval
                }
            ])


            // Refresh conversation navigation after
            // a successfully completed chat request.

            try {

                const data = await request(
                    '/conversations?limit=20&offset=0',
                    { signal: controller.signal }
                )

                if (!controller.signal.aborted) {

                    const list =
                        ConversationListSchema.parse(data)

                    setConversations(list.items)

                    setConversationOffset(
                        list.items.length
                    )

                    setHasMoreConversations(
                        list.has_more
                    )
                }

            } catch {

                if (!controller.signal.aborted) {

                    setHistoryError(
                        'Your message was sent, but conversation navigation could not be refreshed.'
                    )
                }
            }

            return true

        } catch (failure) {

            if (controller.signal.aborted) {

                return false
            }

            if (
                failure instanceof ApiError &&
                failure.status === 502
            ) {

                setError(
                    'The AI assistant is temporarily unavailable. Please try again later.'
                )

            } else if (
                failure instanceof ApiError &&
                failure.status === 429
            ) {

                setError(
                    'Too many requests. Please wait before sending another message.'
                )

            } else if (
                failure instanceof ApiError &&
                failure.status === 401
            ) {

                setError(
                    'Your session has expired. Please sign in again.'
                )

            } else {

                setError(
                    'Unable to confirm the response. Check your connection before trying again.'
                )
            }

            return false

        } finally {

            if (activeRequest.current === controller) {

                activeRequest.current = null
            }
        }
    }


    // SHARED HISTORY REQUEST LIFECYCLE

    async function runHistoryTask(
        task: (signal: AbortSignal) => Promise<void>
    ) {

        if (
            activeRequest.current ||
            historyRequest.current
        ) {

            return
        }

        const controller = new AbortController()

        historyRequest.current = controller

        setIsLoadingHistory(true)
        setHistoryError(null)

        try {

            await task(controller.signal)

        } catch {

            if (!controller.signal.aborted) {

                setHistoryError(
                    'Unable to load conversation history. Please try again.'
                )
            }

        } finally {

            if (historyRequest.current === controller) {

                historyRequest.current = null

                if (!controller.signal.aborted) {

                    setIsLoadingHistory(false)
                }
            }
        }
    }


    // SELECT A PREVIOUS CONVERSATION

    async function selectConversation(id: string) {

        await runHistoryTask(async signal => {

            const history = await fetchConversation(
                request,
                id,
                signal
            )

            if (signal.aborted) return

            setConversationId(id)

            setMessages(
                history.messages.items.map(
                    toChatMessage
                )
            )

            setNextBeforeId(
                history.messages.next_before_id
            )

            setApprovals(
                history.approvals.items
            )

            setApprovalOffset(
                history.approvals.items.length
            )

            setHasMoreApprovals(
                history.approvals.has_more
            )

            setError(null)

            setHistoryReady(true)
        })
    }


    // LOAD OLDER MESSAGES

    async function loadOlderMessages() {

        if (
            conversationId === null ||
            nextBeforeId === null
        ) return

        await runHistoryTask(async signal => {

            const data = await request(
                `/conversations/${conversationId}/messages?limit=50&before_id=${nextBeforeId}`,
                { signal }
            )

            if (signal.aborted) return

            const page = MessageHistorySchema.parse(data)

            setMessages(previous => [

                ...page.items.map(toChatMessage),

                ...previous
            ])

            setNextBeforeId(page.next_before_id)
        })
    }


    // LOAD MORE CONVERSATIONS

    async function loadMoreConversations() {

        if (!hasMoreConversations) return

        await runHistoryTask(async signal => {

            const data = await request(
                `/conversations?limit=20&offset=${conversationOffset}`,
                { signal }
            )

            if (signal.aborted) return

            const page = ConversationListSchema.parse(data)

            setConversations(previous => {

                const known = new Set(
                    previous.map(
                        item => item.conversation_id
                    )
                )

                return [
                    ...previous,

                    ...page.items.filter(
                        item => !known.has(
                            item.conversation_id
                        )
                    )
                ]
            })

            setConversationOffset(
                page.offset + page.items.length
            )

            setHasMoreConversations(page.has_more)
        })
    }


    // LOAD MORE APPROVALS

    async function loadMoreApprovals() {

        if (
            !conversationId ||
            !hasMoreApprovals
        ) return

        await runHistoryTask(async signal => {

            const data = await request(
                `/conversations/${conversationId}/approvals?limit=20&offset=${approvalOffset}`,
                { signal }
            )

            if (signal.aborted) return

            const page = ApprovalHistorySchema.parse(data)

            setApprovals(previous => {

                const known = new Set(
                    previous.map(item => item.approval_id)
                )

                return [
                    ...previous,

                    ...page.items.filter(
                        item => !known.has(item.approval_id)
                    )
                ]
            })

            setApprovalOffset(
                page.offset + page.items.length
            )

            setHasMoreApprovals(page.has_more)
        })
    }


    function retryHistory() {

        if (
            activeRequest.current ||
            historyRequest.current
        ) return

        setMessages([])
        setConversations([])
        setApprovals([])
        setConversationId(null)
        setNextBeforeId(null)
        setConversationOffset(0)
        setApprovalOffset(0)
        setHasMoreConversations(false)
        setHasMoreApprovals(false)
        setHistoryError(null)
        setError(null)
        setHistoryReady(false)
        setIsLoadingHistory(true)

        setRestoreAttempt(value => value + 1)
    }


    function startNewConversation() {

        if (
            activeRequest.current ||
            historyRequest.current
        ) return

        setMessages([])

        setConversationId(null)

        setApprovals([])

        setNextBeforeId(null)

        setHasMoreApprovals(false)

        setApprovalOffset(0)

        setError(null)

        setHistoryError(null)

        setHistoryReady(true)

        mutation.reset()
    }


    return {

        messages,

        conversationId,

        conversations,

        approvals,

        error,

        historyError,

        historyReady,

        isLoadingHistory,

        hasMoreMessages: nextBeforeId !== null,

        hasMoreConversations,

        hasMoreApprovals,

        isSending: mutation.isPending,

        pendingMessage: mutation.isPending
            ? mutation.variables?.message
            : undefined,

        sendMessage,

        startNewConversation,

        selectConversation,

        loadOlderMessages,

        loadMoreConversations,

        loadMoreApprovals,

        retryHistory
    }
}
