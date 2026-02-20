# HW5 - Product API

A Go-based Product API implementing the Product endpoints from the e-commerce OpenAPI specification. Deployed to AWS ECS/ECR using Terraform.

## Project Structure

| Location | Description |
|----------|-------------|
| `src/main.go` | Product API server (Go + Gin framework) |
| `src/go.mod` / `src/go.sum` | Go module dependencies |
| `src/Dockerfile` | Multi-stage Docker build (golang:1.24-alpine builder, alpine runtime) |
| `terraform/` | Terraform infrastructure (provider.tf, variables.tf, main.tf, outputs.tf) |
| `terraform/modules/` | Modular resources: network, ecr, ecs, logging |
| `api.yaml` | Full OpenAPI specification for the e-commerce system |
| `locustfile.py` | Locust load testing with HttpUser and FastHttpUser |
| `.gitignore` | Excludes .terraform/, *.tfstate, *.tfvars, .env, *.pem, binaries |

## Deployment Instructions

### Prerequisites

- Go 1.24+ installed
- AWS CLI configured with credentials
- Terraform installed (`brew install terraform`)
- Docker installed and running

### Step 1: Set AWS Credentials

Copy credentials from AWS Academy Learner Lab (AWS Details > Show > AWS CLI):

```bash
export AWS_ACCESS_KEY_ID="ASIA..."
export AWS_SECRET_ACCESS_KEY="..."
export AWS_SESSION_TOKEN="..."
export AWS_DEFAULT_REGION="us-west-2"
```

Verify: `aws sts get-caller-identity`

### Step 2: Deploy with Terraform

```bash
cd HW5/terraform
terraform init
terraform plan
terraform apply
```

This builds the Docker image, pushes it to ECR, and creates the ECS Fargate service.

### Step 3: Find Your Public IP

```bash
CLUSTER=$(terraform output -raw ecs_cluster_name)
TASK_ARN=$(aws ecs list-tasks --cluster $CLUSTER --query 'taskArns[0]' --output text)
ENI=$(aws ecs describe-tasks --cluster $CLUSTER --tasks $TASK_ARN \
  --query 'tasks[0].attachments[0].details[?name==`networkInterfaceId`].value' --output text)
aws ec2 describe-network-interfaces --network-interface-ids $ENI \
  --query 'NetworkInterfaces[0].Association.PublicIp' --output text
```

### Step 4: Test

Replace `<HOST>` with your public IP or `localhost:8080` if running locally.

```bash
curl http://<HOST>:8080/products/1
```

### Running Locally (without AWS)

```bash
cd HW5/src
go run main.go
# Server starts on http://localhost:8080
```

Or with Docker:

```bash
cd HW5/src
docker build -t hw5-product-api .
docker run -p 8080:8080 hw5-product-api
```

### Tear Down

```bash
cd HW5/terraform
terraform destroy
```

## API Response Code Examples

The server pre-seeds 3 products (IDs 1-3) on startup.

### 200 OK - Get existing product

```bash
curl -s http://localhost:8080/products/1
```
```json
{"product_id":1,"sku":"ABC-123-XYZ","manufacturer":"Acme Corporation","category_id":10,"weight":1250,"some_other_id":100}
```

### 201 Created - Create a new product

```bash
curl -s -X POST http://localhost:8080/products -H "Content-Type: application/json" -d '{"sku":"NEW-001-SKU","manufacturer":"Test Corp","category_id":5,"weight":750,"some_other_id":42}'
```
```json
{"product_id":4,"sku":"NEW-001-SKU","manufacturer":"Test Corp","category_id":5,"weight":750,"some_other_id":42}
```

### 204 No Content - Update product details

```bash
curl -s -w "HTTP_CODE: %{http_code}\n" -X POST http://localhost:8080/products/1/details -H "Content-Type: application/json" -d '{"product_id":1,"sku":"UPDATED-SKU","manufacturer":"New Mfg","category_id":15,"weight":2000,"some_other_id":999}'
```
```
HTTP_CODE: 204
```

### 400 Bad Request - Invalid product ID

```bash
curl -s http://localhost:8080/products/abc
```
```json
{"error":"INVALID_INPUT","message":"Invalid product ID","details":"Product ID must be a positive integer"}
```

### 400 Bad Request - Missing required fields

```bash
curl -s -X POST http://localhost:8080/products -H "Content-Type: application/json" -d '{"sku":"","manufacturer":"","category_id":0,"weight":-1,"some_other_id":0}'
```
```json
{"error":"INVALID_INPUT","message":"Missing required field","details":"sku is required"}
```

### 400 Bad Request - Invalid body on update

```bash
curl -s -X POST http://localhost:8080/products/1/details -H "Content-Type: application/json" -d '{"sku":""}'
```
```json
{"error":"INVALID_INPUT","message":"Missing required field","details":"sku is required"}
```

### 404 Not Found - Get nonexistent product

```bash
curl -s http://localhost:8080/products/999
```
```json
{"error":"NOT_FOUND","message":"Product not found","details":"No product with ID 999"}
```

### 404 Not Found - Update nonexistent product

```bash
curl -s -X POST http://localhost:8080/products/999/details -H "Content-Type: application/json" -d '{"product_id":999,"sku":"X","manufacturer":"X","category_id":1,"weight":1,"some_other_id":1}'
```
```json
{"error":"NOT_FOUND","message":"Product not found","details":"No product with ID 999"}
```
