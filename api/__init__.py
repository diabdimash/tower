# api/__init__.py
"""
The HTTP API over backend/ (ADR 0005): the React frontend's only way in.

create_app(backend) builds the FastAPI app; each module in routes/ covers one
area and only translates HTTP to backend calls and back. Nothing here
computes anything engineering-relevant (ADR 0002), and the response models
are the backend's own domain models, so the TypeScript types generated from
the OpenAPI schema match them exactly.
"""
