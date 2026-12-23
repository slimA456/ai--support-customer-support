import { Suspense } from 'react'

import {
    Headset,
    LayoutDashboard,
    MessageSquare,
    Package,
    Ticket,
    LogOut
} from 'lucide-react'

import {
    NavLink,
    Outlet,
    useLocation
} from 'react-router'

import { useAuth } from '../hooks/useAuth'

import PageErrorBoundary from '../components/PageErrorBoundary'

import PageLoading from '../components/PageLoading'


const navigation = [

    {
        label: 'Overview',
        path: '/',
        icon: LayoutDashboard
    },

    {
        label: 'AI Assistant',
        path: '/assistant',
        icon: MessageSquare
    },

    {
        label: 'Orders',
        path: '/orders',
        icon: Package
    },

    {
        label: 'Support Tickets',
        path: '/tickets',
        icon: Ticket
    }
]


export default function AppShell() {

    const { user, signOut } = useAuth()

    const location = useLocation()


    return (
        <div className="min-h-screen w-full min-w-0 md:flex">


            <a

                href="#main-content"

                className="
                    sr-only
                    focus:not-sr-only
                    focus:fixed
                    focus:left-4
                    focus:top-4
                    focus:z-50
                    focus:rounded-lg
                    focus:bg-white
                    focus:px-4
                    focus:py-3
                    focus:text-blue-700
                    focus:shadow-lg
                "
            >

                Skip to main content

            </a>


            <aside className="
                bg-slate-950 p-4 text-white
                md:min-h-screen md:w-64
                md:shrink-0 md:p-5
            ">

                <div className="
                    mb-5 flex items-center gap-3
                    md:mb-8
                ">

                    <div className="
                        rounded-xl bg-blue-600 p-2
                    ">

                        <Headset
                            size={24}
                            aria-hidden="true"
                        />

                    </div>

                    <span className="text-xl font-bold">
                        SupportAI
                    </span>

                </div>


                <nav

                    aria-label="Main navigation"

                    className="
                        grid min-w-0 grid-cols-2 gap-2
                        md:flex md:flex-col
                    "
                >

                    {navigation.map(item => {

                        const Icon = item.icon

                        return (
                            <NavLink

                                key={item.path}

                                to={item.path}

                                end={item.path === '/'}

                                className={({ isActive }) =>

                                    `flex min-h-11 min-w-0 items-center
                                    gap-2 rounded-lg px-3 py-3
                                    text-sm font-medium
                                    transition-colors
                                    focus-visible:outline-2
                                    focus-visible:outline-offset-2
                                    focus-visible:outline-blue-400
                                    md:gap-3 md:px-4
                                    ${
                                        isActive

                                            ? 'bg-blue-600 text-white'

                                            : 'text-slate-300 hover:bg-slate-800'
                                    }`
                                }
                            >

                                <Icon

                                    size={19}

                                    className="shrink-0"

                                    aria-hidden="true"
                                />

                                <span className="min-w-0 break-words">{item.label}</span>

                            </NavLink>
                        )
                    })}

                </nav>

            </aside>


            <div className="min-w-0 flex-1">

                <header className="
                    flex flex-wrap items-center
                    justify-between gap-3
                    border-b border-slate-200
                    bg-white px-4 py-4
                    sm:px-6 sm:py-5
                ">

                    <p className="
                        text-sm font-medium
                        text-slate-600
                    ">
                        Customer workspace
                    </p>


                    <div className="
                        flex w-full min-w-0 max-w-full sm:w-auto
                        items-center gap-3
                    ">

                        <span

                            title={user?.email}

                            className="
                                min-w-0 flex-1 sm:max-w-48
                                truncate text-sm
                                text-slate-600
                            "
                        >

                            {user?.email}

                        </span>


                        <button

                            type="button"

                            onClick={signOut}

                            className="
                                flex shrink-0 items-center gap-2
                                rounded-lg border
                                border-slate-200 px-3 py-2
                                text-sm hover:bg-slate-100
                                focus-visible:outline-2
                                focus-visible:outline-offset-2
                                focus-visible:outline-blue-600
                            "
                        >

                            <LogOut

                                size={16}

                                aria-hidden="true"
                            />

                            Log out

                        </button>

                    </div>

                </header>


                <main

                    id="main-content"

                    tabIndex={-1}

                    className="
                        mx-auto w-full min-w-0 max-w-6xl
                        p-4 sm:p-6 md:p-10
                        focus:outline-none
                    "
                >

                    <PageErrorBoundary
                        key={location.pathname}
                    >

                        <Suspense fallback={<PageLoading />}>

                            <Outlet />

                        </Suspense>

                    </PageErrorBoundary>

                </main>

            </div>

        </div>
    )
}
