 # 1. Observability Implementation

## Current State
- "No exporters… no telemetry collected" warning at startup
- No request metrics or GPU monitoring

## Proposed Metrics (Prometheus/OpenTelemetry)

### Request Metrics
- `asr_requests_total` (Counter) - by status (success/error)
- `asr_request_duration_seconds` (Histogram) - end-to-end latency
- `asr_chunk_duration_seconds` (Histogram) - per-chunk processing time
- `asr_queue_time_seconds` (Histogram) - time waiting for model lock

### Resource Metrics  
- `asr_gpu_memory_bytes` (Gauge) - allocated/reserved VRAM
- `asr_gpu_utilization_percent` (Gauge) - GPU compute utilization
- `asr_model_loaded` (Gauge) - 1 if loaded, 0 otherwise
- `asr_model_load_duration_seconds` (Gauge) - time to load model

### Error Tracking
- `asr_errors_total` (Counter) - by error type
- `asr_timeouts_total` (Counter) - request timeouts

## Implementation Notes
- Add `prometheus-client>=0.20.0` to dependencies
- Create `/metrics` endpoint in api.py
- Instrument transcribe() with timing decorators
- Consider OpenTelemetry for distributed tracing if needed


# 2. Load / Unload Weights

I need to implement a load / unlaod api end-point so I can keep the container running while unloading the weights if the model is un-used / need to be unloaded for another model to run.