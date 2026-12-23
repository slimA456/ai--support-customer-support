import { lazy } from 'react'

import {
    BrowserRouter,
    Routes,
    Route,
    Link
} from 'react-router'

import {
    QueryClientProvider
} from '@tanstack/react-query'

import { queryClient } from './api/queryClient'

import AuthProvider from './features/auth/AuthProvider'
import ProtectedRoute from './routes/ProtectedRoute'

import CustomerProfileGate from './routes/CustomerProfileGate'

import AppShell from './layouts/AppShell'

import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'


const OverviewPage = lazy(() => import('./pages/OverviewPage'))

const AssistantPage = lazy(() => import('./pages/AssistantPage'))

const CustomerHistoryPage = lazy(() => import('./pages/CustomerHistoryPage'))


export default function App() {

    return (
        <QueryClientProvider client={queryClient}>

            <AuthProvider>

                <BrowserRouter>

                    <Routes>

                        <Route
                            path="/login"
                            element={<LoginPage />}
                        />

                        <Route
                            path="/register"
                            element={<RegisterPage />}
                        />

                        <Route element={<ProtectedRoute />}>

                            <Route element={<CustomerProfileGate />}>

                                <Route element={<AppShell />}>

                                    <Route
                                        index
                                        element={<OverviewPage />}
                                    />

                                    <Route
                                        path="assistant"
                                        element={<AssistantPage />}
                                    />

                                    <Route
                                        path="orders"
                                        element={
                                            <CustomerHistoryPage
                                                key="orders"
                                                kind="orders"
                                            />
                                        }
                                    />

                                    <Route
                                        path="tickets"
                                        element={
                                            <CustomerHistoryPage
                                                key="tickets"
                                                kind="tickets"
                                            />
                                        }
                                    />

                                    <Route
                                        path="*"
                                        element={
                                            <div className="space-y-4">

                                                <h1 className="text-2xl font-bold">
                                                    Page not found
                                                </h1>

                                                <Link
                                                    to="/"
                                                    className="text-blue-600 underline"
                                                >
                                                    Return to overview
                                                </Link>

                                            </div>
                                        }
                                    />

                                </Route>

                            </Route>

                        </Route>

                    </Routes>

                </BrowserRouter>

            </AuthProvider>

        </QueryClientProvider>
    )
}
