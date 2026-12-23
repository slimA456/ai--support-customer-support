import {

    describe,
    expect,
    it,
    vi

} from 'vitest'

import {
    render,
    screen
} from '@testing-library/react'

import userEvent from '@testing-library/user-event'

import StatusBadge from '../components/StatusBadge'

import HistoryPagination from '../components/HistoryPagination'

import ChatComposer from '../components/chat/ChatComposer'


describe('StatusBadge', () => {

    it('displays the supplied status', () => {

        render(
            <StatusBadge status="delivered" />
        )

        expect(
            screen.getByText('delivered')
        ).toBeInTheDocument()
    })
})


describe('HistoryPagination', () => {

    it('disables Previous on the first page', () => {

        render(
            <HistoryPagination

                offset={0}

                limit={20}

                itemCount={20}

                hasMore={true}

                disabled={false}

                onPrevious={vi.fn()}

                onNext={vi.fn()}

            />
        )

        expect(

            screen.getByRole('button', {
                name: 'Previous'
            })

        ).toBeDisabled()
    })


    it('disables Next on the final page', () => {

        render(
            <HistoryPagination

                offset={20}

                limit={20}

                itemCount={5}

                hasMore={false}

                disabled={false}

                onPrevious={vi.fn()}

                onNext={vi.fn()}

            />
        )

        expect(

            screen.getByRole('button', {
                name: 'Next'
            })

        ).toBeDisabled()
    })


    it('calls onNext when Next is clicked', async () => {

        const user = userEvent.setup()

        const onNext = vi.fn()

        render(
            <HistoryPagination

                offset={0}

                limit={20}

                itemCount={20}

                hasMore={true}

                disabled={false}

                onPrevious={vi.fn()}

                onNext={onNext}

            />
        )

        await user.click(

            screen.getByRole('button', {
                name: 'Next'
            })
        )

        expect(onNext).toHaveBeenCalledTimes(1)
    })
})


describe('ChatComposer', () => {

    it('disables sending an empty message', () => {

        render(
            <ChatComposer

                isSending={false}

                onSend={vi.fn(async () => true)}

            />
        )

        expect(

            screen.getByRole('button', {
                name: 'Send message'
            })

        ).toBeDisabled()
    })


    it('submits the typed message', async () => {

        const user = userEvent.setup()

        const onSend = vi.fn(async () => true)

        render(
            <ChatComposer

                isSending={false}

                onSend={onSend}

            />
        )

        await user.type(

            screen.getByRole('textbox', {
                name: 'Chat message'
            }),

            'Hello SupportAI'
        )

        await user.click(

            screen.getByRole('button', {
                name: 'Send message'
            })
        )

        expect(onSend).toHaveBeenCalledWith(
            'Hello SupportAI'
        )
    })


    it('disables the composer while sending', () => {

        render(
            <ChatComposer

                isSending={true}

                onSend={vi.fn(async () => true)}

            />
        )

        expect(

            screen.getByRole('textbox', {
                name: 'Chat message'
            })

        ).toBeDisabled()

        expect(

            screen.getByRole('button', {
                name: 'Send message'
            })

        ).toBeDisabled()
    })
})
