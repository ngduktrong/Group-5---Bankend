# API

Interactive documentation is available at `/docs` when the application is running.

## Endpoints

- `GET /health`
- `GET /api/v1/feedbacks`
- `GET /api/v1/feedbacks/management`
- `GET /api/v1/feedbacks/owner/by-topic?topic=Cơ sở vật chất`
- `POST /api/v1/feedbacks/intern`
- `GET /api/v1/feedbacks/by-topic?topic=UI`
- `POST /api/v1/feedbacks`
- `GET /api/v1/topics`
- `POST /api/v1/topics`

## Submit feedback

`POST /api/v1/feedbacks` accepts this contract:

- `content` (string, required): 1–10,000 characters; whitespace is trimmed and
  blank content is rejected with HTTP 422.
- `topic` (string or `null`, optional): maximum 255 characters. Omit it or send
  `null` when the user does not select a topic. Blank topic becomes `null`.
- `topic_source` (`manual` or `null`, optional): omit it for normal form input;
  when a topic is supplied the server defaults it to `manual`. With no topic,
  the server calls `classify(content)` and stores the result with
  `topic_source: "classified"`.

The intern-facing form should use `POST /api/v1/feedbacks/intern` and send
only `{"content": "..."}`. The topic is assigned and saved by the backend;
clients cannot send a manual topic through this route.

For role-specific screens:

- Intern: `POST /api/v1/feedbacks/intern`
- Management: `GET /api/v1/feedbacks/management`
- Owner: `GET /api/v1/feedbacks/owner/by-topic?topic=<topic>`

The existing `POST /api/v1/feedbacks`, `GET /api/v1/feedbacks`, and
`GET /api/v1/feedbacks/by-topic` remain available for compatibility.

Unknown request fields are rejected with HTTP 422. Clients should send only
the fields above.

```json
{
  "topic": "UI",
  "content": "Improve the dashboard",
  "topic_source": "manual"
}
```

Successful requests respond with HTTP 201 and the persisted feedback, including
`id`, normalized `content`, `topic`, `topic_source`, `created_at`, and
`updated_at`. Invalid input responds with HTTP 422 and FastAPI's standard
`detail` array, including the field location and validation message.
`GET /api/v1/feedbacks` returns persisted feedbacks ordered newest first.

`GET /api/v1/feedbacks/by-topic` requires a `topic` query parameter containing
1–255 non-whitespace characters. It returns only feedbacks whose topic exactly
matches the supplied value, together with the result count:

```json
{
  "items": [],
  "count": 0
}
```

An unknown topic returns HTTP 200 with an empty `items` list and `count` of
`0`. The existing unfiltered feedback endpoint keeps its original response
shape.

## Topics

- `GET /api/v1/topics` returns persisted topics alphabetically by name.
- `POST /api/v1/topics` accepts `{"name": "UI"}` and returns HTTP 201 with
  the created topic. Names are trimmed, must contain 1–255 characters, and
  must be unique. Blank or oversized names return HTTP 422; duplicate names
  return HTTP 409.

The compatibility endpoints `GET /api/feedbacks` and `POST /api/feedbacks`
expose the same newest-first feedback list and creation payload as `/api/v1/feedbacks`.

## Frontend integration checklist

1. Submit only `content` and, when selected, `topic`. The browser should omit
   `topic_source`; the API sets it to `manual` for a supplied topic.
2. Treat HTTP 201 as success and clear the form only after receiving it.
3. For HTTP 422, read `detail`; each item provides `loc` and `msg` for field
   feedback. Keep the entered text so the user can correct or retry it.
4. For network or server errors, show a retry message and keep the form values.
5. Do not attach name, email, account ID, or other identity fields to this
   request. The current feedback table stores no sender identity.

