# Wardrobe Assistant MVP --- Development Sequence

## Goal

Build a working end-to-end wardrobe assistant MVP with this flow:

1.  A user uploads a clothing photo.
2.  The backend receives and validates the image.
3.  The image is stored in Supabase Storage.
4.  An AI vision model analyzes the clothing item.
5.  The analysis is saved in Supabase PostgreSQL.
6.  React displays the uploaded photo and its descriptions.
7.  The deployed frontend and backend work together in the cloud.

The MVP should prioritize one complete vertical slice over a large
feature set. Authentication, outfit recommendations, editing workflows,
and advanced semantic search can follow after this flow works reliably.

## Architecture

``` text
Browser
  |
  v
React frontend (Vercel)
  |
  | POST /api/wardrobe
  | multipart/form-data: image
  v
FastAPI backend (Vercel)
  |
  +----> AI vision provider
  |        |
  |        +----> structured clothing analysis
  |
  +----> Supabase Storage
  |        |
  |        +----> original image
  |
  +----> Supabase PostgreSQL
           |
           +----> wardrobe_items record
  |
  v
React gallery
  |
  +----> photo + item details
```

### Responsibilities

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  React                               Select and upload photos; display
                                      wardrobe items

  FastAPI                             Validate uploads, coordinate AI
                                      analysis, Storage, and database
                                      operations

  AI vision provider                  Return structured clothing
                                      attributes and descriptions

  Supabase Storage                    Persist original image files

  Supabase PostgreSQL                 Persist item metadata and
                                      AI-generated analysis

  Vercel                              Host the frontend and backend
  -----------------------------------------------------------------------

The AI provider must only be called by the backend. Never put an AI API
key, database password, or Supabase service-role key in frontend code or
a `VITE_` environment variable.

------------------------------------------------------------------------

## 1. Supabase project

**Status: Completed**

### Tasks

-   [x] Create a Supabase project.
-   [x] Confirm that the PostgreSQL database is available.
-   [ ] Create a Storage bucket for clothing photos.
-   [ ] Decide whether the bucket is private. The recommended starting
    point is private.
-   [ ] Define how the backend will access Storage.
-   [ ] Keep database credentials and Storage secrets in backend
    environment variables.

### Storage design

Use a bucket such as:

``` text
wardrobe-images
```

Use unique object paths so uploaded files do not overwrite one another.
For example:

``` text
<user-id>/<item-id>/original.jpg
```

Until authentication exists, a temporary development path can be used.
Do not treat a client-supplied user ID as proof of ownership.

### Completion criteria

-   The Supabase project is available.
-   The `wardrobe_items` table exists.
-   The backend has the credentials it needs without exposing them to
    the browser.
-   The Storage bucket exists and its access policy is understood.

------------------------------------------------------------------------

## 2. FastAPI database connection

**Status: Database connectivity tested; ORM model created**

### Tasks

-   [x] Add SQLAlchemy and the PostgreSQL driver to backend
    dependencies.
-   [x] Configure the database connection in `backend/database.py`.
-   [x] Store `DATABASE_URL` in the backend's local environment file.
-   [x] Pass the environment file to the backend container through
    Docker Compose.
-   [x] Test the database connection from FastAPI.
-   [x] Create `backend/models.py` with the `WardrobeItem` ORM model.
-   [ ] Import the model from the application so it is loaded at
    startup.
-   [ ] Add a database session dependency for request handlers.

### Expected files

``` text
backend/
├── database.py
├── models.py
├── main.py
├── requirements.txt
└── .env
```

### Database model

The `WardrobeItem` model maps to the existing `public.wardrobe_items`
table.

The table stores:

-   Item identity and ownership (`id`, `user_id`)
-   Basic clothing information (`name`, `category`, `subcategory`,
    colors, material, pattern)
-   A human-readable `display_description`
-   A semantic `matching_description`
-   Flexible structured attributes in `attributes` (`JSONB`)
-   The image's Storage object path in `image_path`
-   Creation and update timestamps

The actual image binary belongs in Supabase Storage, not in PostgreSQL.

### Completion criteria

-   FastAPI can connect to Supabase PostgreSQL.
-   The ORM model matches the table schema.
-   A backend route can insert a test record and retrieve it.

------------------------------------------------------------------------

## 3. Photo upload

**Status: Not started**

### Tasks

#### Backend

-   [ ] Add an upload endpoint: `POST /api/wardrobe`.
-   [ ] Accept the image as `multipart/form-data`.
-   [ ] Validate that a file was supplied.
-   [ ] Validate supported image formats (for example, JPEG, PNG, and
    WebP).
-   [ ] Enforce a reasonable maximum upload size.
-   [ ] Generate a unique item ID and object path.
-   [ ] Return clear validation errors for unsupported or invalid files.

#### Frontend

-   [ ] Add a file input that accepts images.
-   [ ] Allow the user to select a photo.
-   [ ] Show a local preview before upload.
-   [ ] Send the image to the FastAPI endpoint using `FormData`.
-   [ ] Show an uploading state.
-   [ ] Display a useful error if the upload fails.

### Suggested API contract

Request:

``` http
POST /api/wardrobe
Content-Type: multipart/form-data
```

Form field:

``` text
file: <image>
```

The endpoint will eventually coordinate Storage, AI analysis, and
database persistence. During the first upload test, it is acceptable to
implement and verify the image-receiving portion before adding the other
integrations.

### Completion criteria

-   React can send a selected image to FastAPI.
-   FastAPI receives the file and validates it.
-   Invalid file types and oversized files are rejected.
-   The frontend displays success or a useful error.

------------------------------------------------------------------------

## 4. Supabase Storage

**Status: Not started**

### Tasks

-   [ ] Create the `wardrobe-images` bucket.
-   [ ] Keep the bucket private initially.
-   [ ] Add backend code to upload the received image.
-   [ ] Use a unique object path for each image.
-   [ ] Save the resulting object path in `wardrobe_items.image_path`.
-   [ ] Implement a way to display private images, such as short-lived
    signed URLs.
-   [ ] Handle Storage failures and avoid leaving orphaned database
    records or files.

### Important design decisions

-   Store the file in Storage, not as a database BLOB.
-   Store only the Storage object path in PostgreSQL.
-   Do not store a temporary signed URL in the database; generate it
    when needed.
-   Keep Storage credentials on the backend.
-   Plan for cleanup if an upload succeeds but a later database
    operation fails.

### Completion criteria

-   An uploaded image appears in the Supabase bucket.
-   Its object path is saved in the database.
-   The backend can generate a usable signed URL for the frontend.

------------------------------------------------------------------------

## 5. AI integration

**Status: Not started**

### Tasks

-   [ ] Choose an AI vision provider and model.
-   [ ] Store the API key as a backend environment variable.
-   [ ] Create a separate AI service module, for example
    `backend/ai_service.py`.
-   [ ] Send the uploaded image to the model from the backend.
-   [ ] Ask the model to return structured JSON.
-   [ ] Validate the returned JSON before saving it.
-   [ ] Handle provider errors, timeouts, and malformed responses.

### Suggested analysis output

The model should return data with a predictable structure:

``` json
{
  "name": "Forest green crew-neck sweater",
  "category": "sweater",
  "subcategory": "crew-neck sweater",
  "primary_color": "forest green",
  "secondary_color": null,
  "material": null,
  "pattern": "solid",
  "display_description": "A forest green crew-neck sweater with a clean, classic look.",
  "matching_description": "Solid forest green long-sleeve crew-neck knit sweater. Suitable for smart-casual outfits and layering in cool weather.",
  "attributes": {
    "season": ["fall", "winter"],
    "formality": "smart casual",
    "neckline": "crew neck",
    "sleeves": "long sleeve",
    "texture": "fine knit",
    "style_tags": ["classic", "minimal"],
    "layering": ["under jacket", "over t-shirt"]
  }
}
```

### Description design

Keep the two descriptions separate:

-   `display_description`: concise and natural, intended for the user
    interface.
-   `matching_description`: precise, information-dense text intended to
    help the matching engine evaluate compatibility.

The structured `attributes` object should remain the source of truth for
individual properties. The matching description complements those
fields; it should not replace them.

Do not ask the model to guess facts that cannot reliably be determined
from a photo. For example, exact fabric composition or brand should
remain unknown unless the image provides reliable evidence.

### Completion criteria

-   The backend can submit an image to the AI provider.
-   The provider returns valid structured data.
-   The backend validates and normalizes the response.
-   AI credentials are never exposed to React.

------------------------------------------------------------------------

## 6. Database persistence

**Status: Table created; persistence endpoint not implemented**

### Tasks

-   [ ] Create a SQLAlchemy session dependency.
-   [ ] Convert the validated AI response into a `WardrobeItem`.
-   [ ] Save the Storage object path in `image_path`.
-   [ ] Save the display and matching descriptions.
-   [ ] Save structured attributes in the `attributes` JSONB column.
-   [ ] Commit the transaction.
-   [ ] Return the saved item's ID and data to React.
-   [ ] Handle database errors and clean up uploaded files when
    appropriate.

### Suggested API endpoints

  Method     Endpoint               Purpose
  ---------- ---------------------- ------------------------------------------
  `POST`     `/api/wardrobe`        Upload, analyze, store, and save an item
  `GET`      `/api/wardrobe`        Retrieve the wardrobe gallery
  `GET`      `/api/wardrobe/{id}`   Retrieve one item
  `DELETE`   `/api/wardrobe/{id}`   Delete an item and its image

For the initial vertical slice, implement `POST` and `GET` first. Add
deletion after the basic flow works.

### Completion criteria

-   Uploading an image creates a database row.
-   The row contains the AI-generated fields and Storage path.
-   A subsequent GET request returns the saved item.
-   The data remains available after the backend restarts.

------------------------------------------------------------------------

## 7. React gallery

**Status: Not started**

### Tasks

-   [ ] Create a wardrobe gallery component.
-   [ ] Fetch items from `GET /api/wardrobe`.
-   [ ] Generate or retrieve signed image URLs through the backend.
-   [ ] Display each photo.
-   [ ] Display the item name and `display_description`.
-   [ ] Optionally display basic attributes such as category and color.
-   [ ] Add loading, empty, and error states.
-   [ ] Refresh the gallery after a successful upload.

### Suggested item card

Each card should initially show:

-   Clothing photo
-   Item name
-   Display description
-   Category
-   Primary color

Keep the matching description and technical attributes out of the main
card for now. They are primarily used by the matching logic and can be
shown in a detail view later.

### Completion criteria

-   The gallery displays items returned by the backend.
-   Photos load correctly from private Storage.
-   Uploading a new item refreshes the gallery.
-   The gallery still works after a page refresh.

------------------------------------------------------------------------

## 8. Vercel deployment

**Status: Frontend and backend projects deployed; end-to-end MVP
deployment not yet verified**

### Tasks

#### Backend project

-   [ ] Confirm the backend Vercel project uses the `backend` root
    directory.
-   [ ] Configure production environment variables:
    -   `DATABASE_URL`
    -   Supabase Storage credentials
    -   AI provider API key
-   [ ] Confirm the backend deployment can connect to Supabase.
-   [ ] Test the deployed API endpoints.

#### Frontend project

-   [ ] Confirm the frontend Vercel project uses the `frontend` root
    directory.
-   [ ] Set `VITE_API_URL` to the deployed backend URL.
-   [ ] Redeploy after changing environment variables.
-   [ ] Confirm the browser can call the backend.

#### Integration and security

-   [ ] Configure FastAPI CORS to allow the deployed frontend origin.
-   [ ] Do not use unrestricted CORS in production.
-   [ ] Verify that no secrets are bundled into frontend assets.
-   [ ] Confirm that database and Storage access are restricted
    appropriately.
-   [ ] Test the complete upload-to-gallery flow in production.

### Completion criteria

The deployed MVP is complete when a user can:

1.  Open the deployed React app.
2.  Upload a clothing photo.
3.  Have FastAPI receive and validate it.
4.  Have the backend store the image in Supabase Storage.
5.  Have the AI model analyze the image.
6.  Have the backend save the result in PostgreSQL.
7.  See the photo and description in the gallery.
8.  Refresh the page and still see the item.

------------------------------------------------------------------------

## Recommended implementation order from here

The Supabase project, database connection, table, and ORM model are
already in place. Continue with:

1.  Finish registering and testing the SQLAlchemy model.
2.  Create the private Supabase Storage bucket.
3.  Implement the basic photo upload endpoint.
4.  Verify that an image is persisted in Storage.
5.  Integrate the AI vision provider.
6.  Save the AI result in PostgreSQL.
7.  Build the React upload and gallery experience.
8.  Verify the complete workflow on Vercel.

## Explicitly out of scope for this MVP

Avoid expanding the first release with features that are not required to
prove the core workflow:

-   User authentication and multi-user permissions
-   Outfit generation and recommendations
-   Vector embeddings and semantic database search
-   Automatic background removal or image editing
-   Advanced wardrobe filters
-   Social sharing
-   Mobile-native application

These can be added after the upload, analysis, persistence, and gallery
workflow is reliable.
