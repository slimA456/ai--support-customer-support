import { useState } from 'react'

import type { FormEvent } from 'react'

import {
    Send,
    LoaderCircle
} from 'lucide-react'


interface ChatComposerProps {

    isSending: boolean

    onSend: (message: string) => Promise<boolean>
}


export default function ChatComposer({

    isSending,

    onSend

}: ChatComposerProps) {

    const [message, setMessage] = useState('')


    async function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault()

        if (
            !message.trim() ||
            isSending
        ) {

            return
        }

        const success = await onSend(message)

        if (success) {

            setMessage('')
        }
    }


    return (
        <form
            onSubmit={handleSubmit}
            className="space-y-2"
        >

            <div className="
                flex items-end gap-3 rounded-xl
                border border-slate-300 bg-white p-3
                focus-within:border-blue-500
                focus-within:ring-2
                focus-within:ring-blue-100
            ">

                <textarea

                    aria-label="Chat message"

                    placeholder="Ask about your orders or support requests..."

                    value={message}

                    onChange={event =>
                        setMessage(event.target.value)
                    }

                    onKeyDown={event => {

                        if (
                            event.key === 'Enter' &&
                            !event.shiftKey &&
                            !event.nativeEvent.isComposing
                        ) {

                            event.preventDefault()

                            event.currentTarget.form?.requestSubmit()
                        }
                    }}

                    maxLength={2000}

                    rows={2}

                    disabled={isSending}

                    className="
                        min-w-0 flex-1 resize-none
                        bg-transparent text-sm
                        outline-none
                        placeholder:text-slate-400
                        disabled:opacity-60
                    "
                />


                <button

                    type="submit"

                    aria-label="Send message"

                    disabled={
                        isSending || !message.trim()
                    }

                    className="
                        flex h-11 w-11 shrink-0
                        items-center justify-center
                        rounded-xl bg-blue-600 text-white
                        hover:bg-blue-700
                        disabled:cursor-not-allowed
                        disabled:opacity-50
                    "
                >

                    {isSending ? (

                        <LoaderCircle
                            size={20}
                            className="animate-spin"
                        />

                    ) : (

                        <Send size={20} />
                    )}

                </button>

            </div>

            <div className="
                flex justify-between
                text-xs text-slate-500
            ">

                <span>
                    Enter to send. Shift + Enter for a new line.
                </span>

                <span>
                    {message.length}/2000
                </span>

            </div>

        </form>
    )
}
