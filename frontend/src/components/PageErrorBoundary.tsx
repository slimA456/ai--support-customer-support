import { Component } from 'react'

import type { ReactNode } from 'react'

import {
    AlertTriangle,
    RefreshCw
} from 'lucide-react'


interface PageErrorBoundaryProps {

    children: ReactNode
}


interface PageErrorBoundaryState {

    hasError: boolean
}


export default class PageErrorBoundary extends Component<

    PageErrorBoundaryProps,

    PageErrorBoundaryState

> {

    state: PageErrorBoundaryState = {

        hasError: false
    }


    static getDerivedStateFromError():
        PageErrorBoundaryState {

        return {

            hasError: true
        }
    }


    render() {

        if (this.state.hasError) {

            return (
                <section

                    role="alert"

                    className="
                        flex min-h-[400px]
                        flex-col items-center
                        justify-center gap-4
                        rounded-xl border
                        border-slate-200 bg-white
                        p-8 text-center
                    "
                >

                    <AlertTriangle

                        size={40}

                        className="text-red-500"

                        aria-hidden="true"
                    />

                    <h1 className="
                        text-xl font-semibold
                        text-slate-900
                    ">
                        Something went wrong
                    </h1>

                    <p className="
                        max-w-sm text-sm
                        text-slate-500
                    ">
                        This page encountered an unexpected
                        problem. You can try again or
                        navigate to another page.
                    </p>


                    <button

                        type="button"

                        onClick={() =>

                            this.setState({

                                hasError: false
                            })
                        }

                        className="
                            inline-flex items-center gap-2
                            rounded-lg bg-blue-600
                            px-4 py-3 text-sm text-white
                            hover:bg-blue-700
                        "
                    >

                        <RefreshCw
                            size={17}
                            aria-hidden="true"
                        />

                        Try again

                    </button>


                    <button

                        type="button"

                        onClick={() =>
                            window.location.reload()
                        }

                        className="
                            text-sm text-slate-600
                            underline
                        "
                    >

                        Reload application

                    </button>

                    <p className="text-xs text-slate-500">
                        Reloading requires you to sign in again.
                    </p>

                </section>
            )
        }


        return this.props.children
    }
}
