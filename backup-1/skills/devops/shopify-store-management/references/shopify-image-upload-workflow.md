# Shopify Image Upload — Working Python Implementation

Complete 4-step flow for uploading product images to Shopify via the GraphQL Admin API.

## The Flow

1. **stagedUploadsCreate** — Get a signed GCS upload URL
2. **curl PUT** — Upload the file to the signed URL
3. **fileCreate** — Register the uploaded file as a MediaImage
4. **fileUpdate** with `referencesToAdd` — Attach the file to a product

## Key Lessons

### Do NOT use productUpdate with media
`CreateMediaInput` does NOT accept `mediaId`. It requires `originalSource` + `mediaContentType` for creating new media inline with the product. To attach already-created MediaImage records to a product, use:

```graphql
fileUpdate(files: [{id: "gid://shopify/MediaImage/...", referencesToAdd: ["gid://shopify/Product/..."]}])
```

### Windows subprocess
On Windows git-bash, `python subprocess.run(['shopify', ...])` fails with `WinError 193`. Always use:
```python
subprocess.run('shopify store execute ...', shell=True, capture_output=True, text=True, timeout=60)
```

### --query-file over --query
Inline `--query '...'` with curly braces causes shell parsing errors on Windows. Write mutations to `.graphql` files and use `--query-file`:

```bash
shopify store execute --store kpx0e5-jn.myshopify.com --allow-mutations --query-file "/tmp/mutation.graphql"
```

### Rate limiting
Add 0.3-0.5s delay between mutations. Shopify's resource-based rate limit allows ~4 requests per second for most stores.

## Python Reference Script

Full working script at `D:/jerrys-brain/labor/upload_images_v3.py`. Key structure:

```python
def upload_image(img_path, product_id, alt_text):
    # Step 1: stagedUploadsCreate
    q1 = f'mutation {{ stagedUploadsCreate(input: [{{resource: PRODUCT_IMAGE filename: "{fname}" mimeType: "image/png" httpMethod: PUT}}]) {{ stagedTargets {{ url }} userErrors {{ field message }} }} }}'
    r1 = gq(q1)  # function that writes query to file, runs CLI, parses JSON
    url = r1.get("stagedUploadsCreate",{}).get("stagedTargets",[{}])[0].get("url")
    
    # Step 2: curl PUT
    requests.put(url, data=open(img_path,'rb'), headers={"Content-Type": "image/png"})
    
    # Step 3: fileCreate
    res_url = url.split('?')[0]
    q3 = f'mutation {{ fileCreate(files: [{{alt: "{alt}" contentType: IMAGE originalSource: "{res_url}"}}]) {{ files {{ id }} userErrors {{ field message }} }} }}'
    r3 = gq(q3)
    file_id = r3["fileCreate"]["files"][0]["id"]
    
    # Step 4: fileUpdate with referencesToAdd
    q4 = f'mutation {{ fileUpdate(files: [{{id: "{file_id}" referencesToAdd: ["{product_id}"]}}]) {{ files {{ id }} userErrors {{ field message }} }} }}'
    gq(q4)
    return file_id
```

## JSON Parsing from CLI Output

Shopify CLI outputs a banner before JSON. Extract by finding first `{` and last `}`:

```python
def parse_shopify_output(output):
    s = output.find('{')
    e = output.rfind('}') + 1
    if s >= 0 and e > s:
        return json.loads(output[s:e])
    return {"_error": output[:200]}
```
