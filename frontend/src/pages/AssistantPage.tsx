import {
    useEffect,
    useRef
} from 'react'

import {
    Bot,
    Plus,
    LoaderCircle,
    AlertCircle
} from 'lucide-react'

import { useChat } from '../hooks/useChat'
import { useAuth } from '../hooks/useAuth'

import ApprovalCard from '../components/chat/ApprovalCard'

import ChatMessage from '../components/chat/ChatMessage'

import ChatComposer from '../components/chat/ChatComposer'


export default function AssistantPage() {

    const { user } = useAuth()

    if (!user) return null

    return <AssistantWorkspace key={user.id} />
}


function AssistantWorkspace() {

    const {
        messages,
        conversationId,
        error,
        isSending,
        pendingMessage,
        sendMessage,
        startNewConversation,
        conversations,
        approvals,
        historyError,
        historyReady,
        isLoadingHistory,
        hasMoreMessages,
        hasMoreConversations,
        hasMoreApprovals,
        selectConversation,
        loadOlderMessages,
        loadMoreConversations,
        loadMoreApprovals,
        retryHistory
    } = useChat()

    const bottomRef = useRef<HTMLDivElement>(null)


    const lastMessageId = messages.at(-1)?.id

    useEffect(() => {

        if (lastMessageId || isSending) {

            bottomRef.current?.scrollIntoView({
                block: 'nearest'
            })
        }

    }, [lastMessageId, isSending, error])


    return (
        <div className="space-y-6">

            <header className="
                flex flex-wrap items-center
                justify-between gap-4
            ">

                <div>

                    <h1 className="
                        text-3xl font-bold tracking-tight
                        text-slate-900
                    ">
                        AI Assistant
                    </h1>

                    <p className="mt-2 text-slate-500">
                        Get help with your orders and support requests.
                    </p>

                </div>


                <button

                    type="button"

                    disabled={
                        isSending ||
                        isLoadingHistory ||
                        (
                            historyReady &&
                            conversationId === null &&
                            messages.length === 0 &&
                            !error
                        )
                    }

                    onClick={startNewConversation}

                    className="
                        inline-flex items-center gap-2
                        rounded-xl border border-slate-300
                        bg-white px-4 py-2.5
                        text-sm font-medium text-slate-700
                        hover:bg-slate-50
                        disabled:opacity-50
                    "
                >

                    <Plus size={18} />

                    New conversation

                </button>

            </header>


            {historyError && (

                <div
                    role="alert"
                    className="
                        rounded-xl border border-red-200
                        bg-red-50 p-4 text-sm text-red-700
                    "
                >

                    <p>{historyError}</p>

                    <button
                        type="button"
                        disabled={isSending || isLoadingHistory}
                        onClick={retryHistory}
                        className="mt-2 font-semibold underline"
                    >
                        Reload conversation history
                    </button>

                </div>
            )}


            <div className="
                grid min-w-0 gap-4
                lg:grid-cols-[230px_minmax(0,1fr)]
            ">

                <aside className="
                    min-w-0 rounded-xl border
                    border-slate-200 bg-white p-3
                    shadow-sm
                ">

                    <h2 className="
                        mb-3 px-2 text-sm font-semibold
                    ">
                        Conversations
                    </h2>

                    {isLoadingHistory && (

                        <p
                            role="status"
                            className="
                                px-2 py-2 text-xs
                                text-slate-500
                            "
                        >
                            Loading conversation history...
                        </p>
                    )}

                    {historyReady &&
                        conversations.length === 0 && (

                        <p className="
                            px-2 text-sm text-slate-500
                        ">
                            No saved conversations
                        </p>
                    )}

                    <nav
                        aria-label="Conversation history"
                        className="
                            max-h-64 space-y-1
                            overflow-y-auto lg:max-h-[65vh]
                        "
                    >

                        {conversations.map(item => (

                            <button

                                key={item.conversation_id}

                                type="button"

                                aria-pressed={
                                    item.conversation_id
                                    === conversationId
                                }

                                disabled={
                                    isSending ||
                                    isLoadingHistory
                                }

                                onClick={() =>
                                    void selectConversation(
                                        item.conversation_id
                                    )
                                }

                                className={`
                                    w-full min-w-0 rounded-lg
                                    px-3 py-2.5 text-left
                                    text-sm disabled:opacity-60
                                    ${
                                        item.conversation_id
                                        === conversationId
                                            ? 'bg-blue-50 text-blue-700'
                                            : 'text-slate-700 hover:bg-slate-50'
                                    }
                                `}
                            >

                                <span className="block font-medium">
                                    Conversation {
                                        item.conversation_id.slice(0, 8)
                                    }
                                </span>

                                <span className="
                                    mt-1 block text-xs
                                    text-slate-500
                                ">

                                    {new Date(
                                        item.last_message_at
                                    ).toLocaleString()}

                                </span>

                            </button>
                        ))}

                    </nav>

                    {hasMoreConversations && (

                        <button
                            type="button"
                            disabled={isLoadingHistory || isSending}
                            onClick={() =>
                                void loadMoreConversations()
                            }
                            className="
                                mt-3 w-full rounded-lg
                                border border-slate-200
                                px-3 py-2 text-xs font-medium
                                text-blue-600
                            "
                        >
                            Load more conversations
                        </button>
                    )}

                </aside>


            <section className="
                flex min-w-0 min-h-[500px] flex-col
                overflow-hidden rounded-xl
                border border-slate-200
                bg-white shadow-sm
            ">

                <div className="
                    flex items-center gap-3
                    border-b border-slate-200 p-4
                ">

                    <div className="
                        flex h-11 w-11 items-center
                        justify-center rounded-xl
                        bg-blue-600 text-white
                    ">
                        <Bot size={24} aria-hidden="true" />
                    </div>

                    <div>

                        <h2 className="font-semibold">
                            SupportAI Assistant
                        </h2>

                        <p className="text-xs text-slate-500">

                            {conversationId
                                ? 'Conversation active'
                                : 'Start a new conversation'}

                        </p>

                    </div>

                </div>


                <div

                    role="log"

                    aria-label="Conversation messages"

                    aria-live="polite"

                    className="
                        max-h-[60vh] min-h-[320px]
                        flex-1 space-y-6
                        overflow-y-auto p-4 sm:p-6
                    "
                >


                    {hasMoreMessages && (

                        <button
                            type="button"
                            disabled={isSending || isLoadingHistory}
                            onClick={() =>
                                void loadOlderMessages()
                            }
                            className="
                                mx-auto block rounded-lg
                                border border-slate-200
                                px-4 py-2 text-xs
                                font-medium text-blue-700
                            "
                        >
                            Load older messages
                        </button>
                    )}


                    {messages.length === 0 &&
                        !isSending &&
                        !isLoadingHistory &&
                        historyReady && (

                        <div className="
                            flex min-h-[270px]
                            flex-col items-center
                            justify-center gap-4 text-center
                        ">

                            <div className="
                                flex h-16 w-16 items-center
                                justify-center rounded-2xl
                                bg-blue-50 text-blue-600
                            ">

                                <Bot size={34} />

                            </div>

                            <h3 className="
                                text-xl font-semibold text-slate-900
                            ">
                                How can I help you?
                            </h3>

                            <p className="
                                max-w-sm text-sm text-slate-500
                            ">
                                Ask about your order status,
                                report an issue or request
                                customer support.
                            </p>

                        </div>
                    )}


                    {messages.map(message => (

                        <ChatMessage
                            key={message.id}
                            conversationId={conversationId}
                            message={message}
                        />

                    ))}


                    {conversationId && approvals.length > 0 && (

                        <section
                            aria-label="Saved support requests"
                            className="space-y-3"
                        >

                            <h3 className="
                                text-sm font-semibold
                                text-slate-700
                            ">
                                Saved support requests
                            </h3>

                            <fieldset
                                disabled={isLoadingHistory || isSending}
                                className="min-w-0 space-y-3"
                            >

                                {approvals.map(approval => (

                                    <div key={approval.approval_id}>

                                        {approval.status === 'pending' ? (

                                            <ApprovalCard

                                                conversationId={
                                                    conversationId
                                                }

                                                approval={{
                                                    approval_id: approval.approval_id,
                                                    order_id: approval.order_id,
                                                    complaint: approval.complaint,
                                                    status: 'pending',
                                                    confirmation_required: true
                                                }}
                                            />

                                        ) : (

                                            <div className="
                                                space-y-2 rounded-xl border
                                                border-slate-200 bg-slate-50
                                                p-4 text-sm
                                            ">

                                                <div className="
                                                    flex flex-wrap
                                                    justify-between gap-2
                                                ">

                                                    <p className="font-semibold">
                                                        Order #{approval.order_id}
                                                    </p>

                                                    <span className="
                                                        rounded-full
                                                        bg-slate-200
                                                        px-2.5 py-1
                                                        text-xs capitalize
                                                    ">
                                                        {approval.status}
                                                    </span>

                                                </div>

                                                <p className="
                                                    break-words
                                                    whitespace-pre-wrap
                                                    text-slate-600
                                                ">
                                                    {approval.complaint}
                                                </p>

                                                {approval.status === 'completed' &&
                                                    approval.ticket_id !== null && (

                                                    <p className="
                                                        font-medium text-emerald-700
                                                    ">
                                                        Ticket ID: #{approval.ticket_id}
                                                    </p>
                                                )}

                                            </div>
                                        )}

                                    </div>
                                ))}

                            </fieldset>

                            {hasMoreApprovals && (

                                <button
                                    type="button"
                                    disabled={isSending || isLoadingHistory}
                                    onClick={() =>
                                        void loadMoreApprovals()
                                    }
                                    className="
                                        text-xs font-medium
                                        text-blue-600
                                    "
                                >
                                    Load more support requests
                                </button>
                            )}

                        </section>
                    )}


                    {isSending && pendingMessage && (

                        <ChatMessage

                            message={{

                                id: 'pending-message',

                                role: 'user',

                                content: pendingMessage
                            }}
                        />
                    )}


                    {isSending && (

                        <div
                            role="status"
                            className="
                                flex items-center gap-3
                                text-sm text-slate-500
                            "
                        >

                            <LoaderCircle
                                size={19}
                                className="
                                    animate-spin text-blue-600
                                "
                            />

                            SupportAI is responding...

                        </div>
                    )}


                    <div ref={bottomRef} />

                </div>


                {error && (

                    <div
                        role="alert"
                        className="
                            mx-4 mb-4 flex items-start gap-3
                            rounded-lg border border-red-200
                            bg-red-50 p-3 text-sm text-red-700
                        "
                    >

                        <AlertCircle
                            size={18}
                            className="shrink-0"
                        />

                        {error}

                    </div>
                )}


                <div className="
                    border-t border-slate-200
                    p-4 sm:p-5
                ">

                    <ChatComposer

                        key={conversationId ?? 'new'}

                        isSending={
                            isSending ||
                            isLoadingHistory ||
                            !historyReady
                        }

                        onSend={sendMessage}
                    />

                </div>

            </section>

            </div>

        </div>
    )
}
