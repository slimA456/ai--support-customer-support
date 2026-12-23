import {
    Bot,
    UserRound
} from 'lucide-react'

import ReactMarkdown from 'react-markdown'

import ApprovalCard from './ApprovalCard'

import type {
    ChatMessage as Message
} from '../../types/chat'


interface ChatMessageProps {

    message: Message

    conversationId?: string | null
}


export default function ChatMessage({

    message,

    conversationId

}: ChatMessageProps) {

    const isUser = message.role === 'user'


    return (
        <div className={`
            flex items-start gap-3
            ${isUser ? 'justify-end' : 'justify-start'}
        `}>

            {!isUser && (

                <div className="
                    flex h-9 w-9 shrink-0
                    items-center justify-center
                    rounded-xl bg-blue-100 text-blue-600
                ">
                    <Bot size={20} aria-hidden="true" />
                </div>
            )}


            <div className="
                min-w-0 max-w-[85%] space-y-3
                sm:max-w-[75%]
            ">

                <p className={`
                    text-xs font-medium text-slate-500
                    ${isUser ? 'text-right' : ''}
                `}>
                    {isUser ? 'You' : 'SupportAI'}
                </p>


                <div className={`
                    break-words rounded-2xl px-4 py-3
                    text-sm leading-relaxed
                    ${
                        isUser
                            ? 'bg-blue-600 text-white'
                            : 'bg-slate-100 text-slate-800'
                    }
                `}>

                    {isUser ? (

                        <p className="whitespace-pre-wrap">
                            {message.content}
                        </p>

                    ) : (

                        <div className="
                            space-y-3
                            [&_p]:leading-relaxed
                            [&_h1]:text-lg
                            [&_h2]:text-base
                            [&_h3]:text-sm
                            [&_h1]:font-semibold
                            [&_h2]:font-semibold
                            [&_h3]:font-semibold
                            [&_ul]:list-disc
                            [&_ol]:list-decimal
                            [&_ul]:pl-5
                            [&_ol]:pl-5
                            [&_pre]:overflow-x-auto
                            [&_pre]:rounded-lg
                            [&_pre]:bg-slate-200
                            [&_pre]:p-3
                            [&_code]:text-xs
                        ">

                            <ReactMarkdown
                                skipHtml
                                disallowedElements={['img', 'a']}
                                unwrapDisallowed
                            >
                                {message.content}
                            </ReactMarkdown>

                        </div>
                    )}

                </div>


                {message.role === 'assistant' &&
                    message.pendingApproval &&
                    conversationId && (

                    <ApprovalCard
                        key={message.pendingApproval.approval_id}
                        conversationId={conversationId}
                        approval={message.pendingApproval}
                    />
                )}

            </div>


            {isUser && (

                <div className="
                    flex h-9 w-9 shrink-0
                    items-center justify-center
                    rounded-xl bg-slate-200 text-slate-600
                ">
                    <UserRound
                        size={20}
                        aria-hidden="true"
                    />
                </div>
            )}

        </div>
    )
}
