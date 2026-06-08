# Webhook Subscriptions (Absorbed Reference)

> This content was absorbed from the `webhook-subscriptions` skill (archived). Webhook subscriptions let external services (GitHub, GitLab, Stripe, CI/CD, IoT) trigger Hermes agent runs by POSTing events to a URL.

## Setup

```bash
hermes webhook list           # Check if platform is enabled
hermes webhook subscribe     # Create a subscription
```

## Creating a Subscription

```bash
hermes webhook subscribe \
  --url "https://hooks.hermes.dev/webhook/..." \
  --events "push,pull_request" \
  --secret "my-webhook-secret"
```

## Event Payload

External services POST JSON events to the webhook URL. The event body becomes part of the agent's context when the run is triggered.

## Managing Subscriptions

```bash
hermes webhook list           # List all subscriptions
hermes webhook delete <id>    # Remove a subscription
hermes webhook logs <id>      # View recent events
```
