import { useRef, useState } from 'react'

import type { FormEvent } from 'react'

import { useCustomerProfile } from '../hooks/useCustomerProfile'

import { useCreateOrder } from '../hooks/useCreateOrder'

import { ApiError } from '../api/client'


interface CreateOrderFormProps {

    onCreated: () => void
}


export default function CreateOrderForm({

    onCreated

}: CreateOrderFormProps) {

    const profile = useCustomerProfile()

    const createOrder = useCreateOrder()

    const submitting = useRef(false)

    const [productName, setProductName] = useState('')

    const [error, setError] = useState('')

    const [success, setSuccess] = useState('')


    async function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {

        event.preventDefault()

        if (submitting.current) {
            return
        }

        setError('')
        setSuccess('')

        const name = productName.trim()


        if (!name || name.length > 150) {

            setError(
                'Enter a product name of 1–150 characters.'
            )

            return
        }


        if (!profile.data) {

            setError('Customer profile is unavailable.')

            return
        }


        submitting.current = true

        try {

            const order = await createOrder.mutateAsync({

                customer_id: profile.data.customer_id,

                product_name: name
            })


            setSuccess(
                `Demo order #${order.id} created successfully.`
            )

            setProductName('')

            onCreated()

        } catch (error) {

            if (
                error instanceof ApiError &&
                error.status === 403
            ) {

                setError(
                    'You are not authorized to create this order.'
                )

            } else {

                setError(
                    'Order creation could not be confirmed. Check your order history before trying again.'
                )
            }

        } finally {

            submitting.current = false
        }
    }


    return (

        <section className="
            rounded-xl border border-slate-200
            bg-white p-5 shadow-sm
        ">

            <h2 className="
                text-lg font-semibold text-slate-900
            ">

                Create a demo order

            </h2>


            <p className="mt-1 text-sm text-slate-500">

                Create a simulated order to test the
                AI customer support workflow.
                No payment or delivery is involved.

            </p>


            <form

                onSubmit={handleSubmit}

                className="mt-4 space-y-4"
            >

                <div>

                    <label

                        htmlFor="product-name"

                        className="
                            mb-2 block text-sm
                            font-medium text-slate-700
                        "
                    >

                        Product name

                    </label>


                    <input

                        id="product-name"

                        type="text"

                        value={productName}

                        onChange={event => {

                            setProductName(event.target.value)

                            setError('')
                            setSuccess('')
                        }}

                        placeholder="e.g. HP Laptop"

                        maxLength={150}

                        required

                        disabled={createOrder.isPending}

                        className="
                            w-full rounded-lg
                            border border-slate-300
                            px-4 py-3 text-sm
                            outline-none
                            focus:border-blue-500
                            focus:ring-2 focus:ring-blue-100
                            disabled:bg-slate-100
                        "
                    />

                </div>


                {profile.isPending && (

                    <p role="status" className="
                        text-sm text-slate-500
                    ">

                        Loading customer profile...

                    </p>
                )}


                {profile.isError && (

                    <p role="alert" className="
                        text-sm text-red-700
                    ">

                        Unable to load your customer profile.

                    </p>
                )}


                {error && (

                    <p role="alert" className="
                        rounded-lg bg-red-50
                        p-3 text-sm text-red-700
                    ">

                        {error}

                    </p>
                )}


                {success && (

                    <p role="status" className="
                        rounded-lg bg-green-50
                        p-3 text-sm text-green-700
                    ">

                        {success}

                    </p>
                )}


                <button

                    type="submit"

                    disabled={
                        createOrder.isPending ||
                        !profile.data ||
                        !productName.trim()
                    }

                    className="
                        rounded-lg bg-blue-600
                        px-5 py-3 text-sm
                        font-semibold text-white
                        hover:bg-blue-700
                        disabled:cursor-not-allowed
                        disabled:opacity-50
                    "
                >

                    {createOrder.isPending
                        ? 'Creating order...'
                        : 'Create demo order'}

                </button>

            </form>

        </section>
    )
}