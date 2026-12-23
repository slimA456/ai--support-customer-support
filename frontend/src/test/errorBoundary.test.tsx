import {

    describe,

    expect,

    it

} from 'vitest'


import {

    render,

    screen

} from '@testing-library/react'


import userEvent from '@testing-library/user-event'


import PageErrorBoundary from '../components/PageErrorBoundary'


describe('Page error boundary', () => {


    it('displays a fallback while preserving surrounding navigation', () => {

        function BrokenComponent(): never {

            throw new Error(
                'Simulated rendering failure'
            )
        }


        render(

            <div>

                <nav aria-label="Main navigation">

                    Navigation available

                </nav>


                <PageErrorBoundary>

                    <BrokenComponent />

                </PageErrorBoundary>

            </div>
        )


        expect(

            screen.getByRole('alert')

        ).toBeInTheDocument()


        expect(

            screen.getByRole('heading', {

                name: 'Something went wrong'
            })

        ).toBeInTheDocument()


        expect(

            screen.getByRole('navigation', {

                name: 'Main navigation'
            })

        ).toBeInTheDocument()
    })


    it('recovers when the rendering problem is resolved', async () => {

        let shouldFail = true


        function RecoverableComponent() {

            if (shouldFail) {

                throw new Error(
                    'Temporary rendering failure'
                )
            }


            return <h2>Page recovered successfully</h2>
        }


        const user = userEvent.setup()


        render(

            <PageErrorBoundary>

                <RecoverableComponent />

            </PageErrorBoundary>
        )


        expect(

            screen.getByRole('alert')

        ).toBeInTheDocument()


        shouldFail = false


        await user.click(

            screen.getByRole('button', {

                name: 'Try again'
            })
        )


        expect(

            await screen.findByRole('heading', {

                name: 'Page recovered successfully'
            })

        ).toBeInTheDocument()


        expect(

            screen.queryByRole('alert')

        ).not.toBeInTheDocument()
    })
})
