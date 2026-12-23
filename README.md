# ReactEdge Intent Engine

## Local configuration

From the repository root, copy the example once and start the API.

```bash
cp -n .env.example .env
docker compose up --build
```

The service reads `.env` from the repository root. Process environment variables
override file values. Git and Docker builds exclude the local file. Keep any
OpenAI key in the API environment only.

- Set `ALLOWED_ORIGINS` to comma-separated browser origins, including the scheme
  and port, without a trailing slash. The example allows `http://localhost`
  and Vite on `http://localhost:5173`. Existing configurations can still use
  `FRONTEND_URL`. Use one name at a time.
- The example loads the interpretation prompt and catalog attributes from
  this API's own `/cdn` routes on port 8000. If you change the internal port
  or `CDN_FOLDER`, update both URLs. A blank `RECOMMENDATION_PROMPT_URL`
  uses the bundled recommendation prompt.
- Leave `OPENAI_API_KEY` blank for local attribute matching and text-based
  Quote recommendations. Add a key to enable model requests. If the
  interpretation prompt is missing, Quote receives an empty filter list.

After editing `.env`, run `docker compose up -d --force-recreate` for Compose.
For a development container with this directory mounted at `/app`, restart
the container to reload the file.

Set the widget's `intentApi.baseUrl` to `http://localhost:8000` for local use.
Interactive API documentation is available at `http://localhost:8000/docs`.

## Check the API

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/v1/intent/interpret \
  -H 'Content-Type: application/json' \
  -d '{"intent":{"text":"blue jacket","signals":{}},"attributes":[{"code":"color","options":[{"label":"Blue","value":"57"}]}]}'
```

With the example configuration the response includes a color filter for value
`57`. Run the configuration and Quote checks in an isolated container.

```bash
docker compose run --rm -e OPENAI_API_KEY= --entrypoint pytest intent-engine -q tests/unit/test_environment.py tests/unit/test_quote_recommendations.py tests/integration/test_quote_cors.py
```

## Launch Python docker service
Local environment in dev mode
```bash
docker build \
  -t intent-service \
  -f docker/Dockerfile \
  .
docker run -p 8000:8000 -v $(pwd):/app intent-service

docker run \
  --network observability \
  -p 8000:8000 \
  -v $(pwd):/app \
  intent-service
docker run -d \
  --network observability \
  --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \
  -p 4317:4317 \
  -p 4318:4318 \
  jaegertracing/all-in-one:latest
docker network create observability
```
## Access the Jaeger service
```bash
http://localhost:16686
```

```bash
docker build -f docker/Dockerfile -t intent-service .
docker run -p 8000:8000 -v $(pwd):/app intent-service
```

## Test sentences
Light jacket for running in cold mornings
Something warm but not too heavy for outside
Lightweight jacket for hiking in cold windy weather
Waterproof jacket for hiking in heavy rain but still breathable
Warm insulated jacket for winter hiking but not too bulky
Something light and breathable for hot summer runs

```bash
docker run -it -v $(pwd):/app -w /app intent-service bash -c "pytest -s"
```

```bash
docker run -it \
-v $(pwd):/app -w /app intent-service bash -c "pytest tests/test_interpret.py::test_explicit_product_type -s"
```

## Empty Cache
```bash
sudo rm .cache/*
```

```bash
curl -X POST http://localhost:8000/v1/intent/interpret \
  -H "Content-Type: application/json" \
  -d '{
    "intent": {
      "text": "Warm insulated jacket for winter hiking but not too bulky",
      "signals": {}
    },
    "attributes": [
      {
        "code": "climate",
        "options": [
          { "label": "Cold", "value": "202" },
          { "label": "Wintry", "value": "210" },
          { "label": "Windy", "value": "209" }
        ]
      },
      {
        "code": "style_general",
        "options": [
          { "label": "Jacket", "value": "117" },
          { "label": "Insulated", "value": "116" },
          { "label": "Lightweight", "value": "119" }
        ]
      },
      {
        "code": "material",
        "options": [
          { "label": "Fleece", "value": "144" },
          { "label": "HeatTec", "value": "151" }
        ]
      }
    ]
  }'
```

```bash
curl -X POST http://localhost:8000/v1/intent/interpret \
    -H "Content-Type: application/json" \
    -d '{
        "intent": {
            "text": "Waterproof jacket for rainy and windy conditions",
            "signals": {}
        },
        "attributes": [
            {
                "code": "climate",
                "options": [
                    { "label": "Cold", "value": "202" },
                    { "label": "Wintry", "value": "210" },
                    { "label": "Windy", "value": "209" },
                    { "label": "Rainy", "value": "211" }
                ]
            },
            {
            "code": "style_general",
                "options": [
                    { "label": "Jacket", "value": "117" },
                    { "label": "Insulated", "value": "116" }
            ]
        }
    ]
}'
```

```bash
curl -X POST http://localhost:8000/v1/intent/interpret \
  -H "Content-Type: application/json" \
  -d '{
    "intent": {
      "text": "I need a lightweight jacket for running in cold weather",
      "signals": {}
    },
    "attributes": [
      {
        "code": "climate",
        "options": [
          { "label": "Cold", "value": "202" },
          { "label": "Wintry", "value": "210" },
          { "label": "Windy", "value": "209" },
          { "label": "Rainy", "value": "211" }
        ]
      },
      {
        "code": "style_general",
        "options": [
          { "label": "Jacket", "value": "117" },
          { "label": "Insulated", "value": "116" }
        ]
      },
      {
        "code": "weight",
        "options": [
          { "label": "Lightweight", "value": "119" },
          { "label": "Midweight", "value": "120" },
          { "label": "Heavyweight", "value": "121" }
        ]
      },
      {
        "code": "material",
        "options": [
          { "label": "Fleece", "value": "144" },
          { "label": "Synthetic", "value": "150" },
          { "label": "Down", "value": "151" }
        ]
      }
    ]
  }'
```

```bash
curl -X POST http://localhost:8000/v1/intent/interpret \
  -H "Content-Type: application/json" \
  -d '{
    "intent": {
      "text": "I need a jacket for hiking on Mars",
      "signals": {}
    },
    "attributes": [
      {
        "code": "climate",
        "options": [
          { "label": "Cold", "value": "202" },
          { "label": "Wintry", "value": "210" },
          { "label": "Windy", "value": "209" },
          { "label": "Rainy", "value": "211" }
        ]
      },
      {
        "code": "style_general",
        "options": [
          { "label": "Jacket", "value": "117" },
          { "label": "Insulated", "value": "116" }
        ]
      },
      {
        "code": "weight",
        "options": [
          { "label": "Lightweight", "value": "119" },
          { "label": "Midweight", "value": "120" },
          { "label": "Heavyweight", "value": "121" }
        ]
      },
      {
        "code": "material",
        "options": [
          { "label": "Fleece", "value": "144" },
          { "label": "Synthetic", "value": "150" },
          { "label": "Down", "value": "151" },
          { "label": "EverCool™", "value": "401" },
          { "label": "CoolTech™", "value": "402" }
        ]
      }
    ]
  }'
```

### Recommendations
```bash
curl -X POST "http://localhost:8000/v1/intent/suggest" \
    -H "Content-Type: application/json" \
    -H "X-Store: en" \
    -H "X-Correlation-Id: 95cbd364-883c-4868-ad7a-dc8778f599cd" \
    -d '{
            "intent": {
                "signals": {
                "climate": {
                    "Cold": 1.0,
                    "Wintry": 1.0
                }
          }
        },
        "products": [
            {
                "sku": "MJ11",
                "title": "Typhon Performance Fleece-lined Jacket",
                "shortDescription": "Ironmen and couch warriors both reach for the Typhon Performance Fleece-lined Jacket.",
                "attributes": {
                    "climate": ["All-Weather", "Spring", "Windy"]
                }
            },
            {
                "sku": "MJ08",
                "title": "Lando Gym Jacket",
                "shortDescription": "The Lando Gym Jacket offers strategic ventilation at perspiration-prone areas, while moisture-wicking technology helps you stay dry.",
                "attributes": {
                    "climate": ["Cool", "Windy", "Mild"]
                }
            },
            {
                "sku": "MJ04",
                "title": "Kenobi Trail Jacket",
                "shortDescription": "Kenobi Trail Jacket – Aside from sealed seams to keep moisture out and body heat in, the Kenobi Trail Vest is all about media convenience.",
                "attributes": {
                    "climate": ["Cold", "Cool", "Spring", "Windy", "Wintry"]
                }
        }
    ]
}'
```

```bash
curl -X POST "http://localhost:8000/v1/intent/suggest" \
    -H "Content-Type: application/json" \
    -H "X-Store: en" \
    -d '{
        "intent": {
        "signals": {
        "climate": {
        "Cold": 1.0,
        "Wintry": 1.0,
        "Windy": 0.5
    }
    }
    },
    "products": [
        {
            "sku": "MJ11",
            "title": "Typhon Performance Jacket",
            "shortDescription": "Lightweight protection for changing weather.",
            "attributes": {
            "climate": ["All-Weather", "Spring", "Windy"]
        }
        },
        {
            "sku": "MJ08",
            "title": "Lando Gym Jacket",
            "shortDescription": "Breathable and flexible for training.",
            "attributes": {
            "climate": ["Cool", "Windy", "Mild"]
        }
        },
        {
            "sku": "MJ04",
            "title": "Kenobi Trail Jacket",
            "shortDescription": "Built for cold and harsh conditions.",
            "attributes": {
            "climate": ["Cold", "Cool", "Windy", "Wintry"]
        }
        },
        {
            "sku": "MJ07",
            "title": "Hoth Expedition Parka",
            "shortDescription": "Extreme protection for freezing climates.",
            "attributes": {
            "climate": ["Cold", "Wintry"]
        }
        }
    ]
}'
```