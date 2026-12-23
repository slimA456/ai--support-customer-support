import { LoaderCircle } from 'lucide-react'


export default function PageLoading() {

    return (
        <div

            role="status"

            aria-live="polite"

            className="space-y-6"

        >

            <div className="
                flex items-center gap-3
                text-sm text-slate-600
            ">

                <LoaderCircle

                    size={20}

                    aria-hidden="true"

                    className="
                        animate-spin
                        motion-reduce:animate-none
                        text-blue-600
                    "
                />

                Loading page...

            </div>


            <div

                aria-hidden="true"

                className="
                    animate-pulse space-y-6
                    motion-reduce:animate-none
                "
            >

                <div className="
                    h-8 w-56 rounded-lg
                    bg-slate-200
                "/>

                <div className="
                    grid gap-6 lg:grid-cols-2
                ">

                    <div className="
                        h-40 rounded-xl
                        bg-slate-200
                    "/>

                    <div className="
                        h-40 rounded-xl
                        bg-slate-200
                    "/>

                </div>

            </div>

        </div>
    )
}
