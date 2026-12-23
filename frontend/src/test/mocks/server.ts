import { http, HttpResponse } from 'msw'
import { setupServer } from 'msw/node'


export const server = setupServer(

    http.get('/api/conversations', () =>

        HttpResponse.json({

            items: [],

            limit: 20,

            offset: 0,

            has_more: false
        })
    )
)
