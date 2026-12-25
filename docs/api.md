# API

Interactive documentation is available at `/docs` when the application is running.

## Endpoints

- `GET /health`
- `GET /api/v1/feedbacks`
- `GET /api/v1/feedbacks/by-topic?topic=Mentor`
- `POST /api/v1/feedbacks`
- `GET /api/v1/topics`
- `POST /api/v1/topics`
- `DELETE /api/v1/topics/{topic_id}`

## Submit feedback

`POST /api/v1/feedbacks` accepts this contract:

- `content` (string, required): 10–1,000 characters after leading and trailing
  whitespace is trimmed. Shorter, longer or blank content is rejected with
  HTTP 422.

The server assigns the topic from the keywords in
`app/core/topic_keywords.json`, so clients must not send `topic` or
`topic_source`. Unknown request fields are rejected with HTTP 422.

```json
{
  "content": "Máy chiếu ở phòng học bị mờ"
}
```

Successful requests respond with HTTP 201 and the persisted feedback:

```json
{
  "id": 1,
  "content": "Máy chiếu ở phòng học bị mờ",
  "topic": "Cơ sở vật chất",
  "created_at": "2026-12-24T09:00:00Z",
  "topic_source": "classified",
  "updated_at": "2026-12-24T09:00:00Z"
}
```

`topic` is one of `Cơ sở vật chất`, `Lịch học`, `Dự án`, `Mentor` or `Khác`;
`Khác` is used when no keyword matches. `topic_source` is `classified` for new
feedback. Invalid input responds with HTTP 422 and FastAPI's standard `detail`
array, including the field location and validation message.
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
- `POST /api/v1/topics` accepts `{"name": "Mentor"}` and returns HTTP 201 with
  the created topic. Names are trimmed, must contain 1–255 characters, and
  must be unique. Blank or oversized names return HTTP 422; duplicate names
  return HTTP 409.
- `DELETE /api/v1/topics/{topic_id}` returns HTTP 204, or HTTP 404 when the
  topic does not exist.

The compatibility endpoints `GET /api/feedbacks` and `POST /api/feedbacks`
expose the same newest-first feedback list and creation payload as `/api/v1/feedbacks`.
The `POST /api/feedbacks` response omits `topic_source` and `updated_at`.

## Frontend integration checklist

1. Submit only `content`. The API assigns `topic` and `topic_source`.
2. Treat HTTP 201 as success and clear the form only after receiving it.
3. For HTTP 422, read `detail`; each item provides `loc` and `msg` for field
   feedback. Keep the entered text so the user can correct or retry it.
4. For network or server errors, show a retry message and keep the form values.
5. Do not attach name, email, account ID, or other identity fields to this
   request. The current feedback table stores no sender identity.

