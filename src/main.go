package main

import (
	"net/http"
	"os"
	"strconv"
	"sync"

	"github.com/gin-gonic/gin"
)

// Product represents the product schema from the OpenAPI spec.
type Product struct {
	ProductID    int    `json:"product_id"`
	SKU          string `json:"sku"`
	Manufacturer string `json:"manufacturer"`
	CategoryID   int    `json:"category_id"`
	Weight       int    `json:"weight"`
	SomeOtherID  int    `json:"some_other_id"`
}

// ErrorResponse represents the error schema from the OpenAPI spec.
type ErrorResponse struct {
	Error   string `json:"error"`
	Message string `json:"message"`
	Details string `json:"details,omitempty"`
}

// In-memory product store protected by a read-write mutex.
var (
	products = map[int]Product{
		1: {ProductID: 1, SKU: "ABC-123-XYZ", Manufacturer: "Acme Corporation", CategoryID: 10, Weight: 1250, SomeOtherID: 100},
		2: {ProductID: 2, SKU: "DEF-456-UVW", Manufacturer: "Globex Inc", CategoryID: 20, Weight: 500, SomeOtherID: 200},
		3: {ProductID: 3, SKU: "GHI-789-RST", Manufacturer: "Initech", CategoryID: 10, Weight: 3000, SomeOtherID: 300},
	}
	mu    sync.RWMutex
	nextID = 4
)

func main() {
	router := gin.Default()
	router.GET("/products/:productId", getProduct)
	router.POST("/products/:productId/details", addProductDetails)
	router.POST("/products", createProduct)

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}
	router.Run(":" + port)
}

// getProduct handles GET /products/:productId
func getProduct(c *gin.Context) {
	id, err := strconv.Atoi(c.Param("productId"))
	if err != nil || id < 1 {
		c.JSON(http.StatusBadRequest, ErrorResponse{
			Error:   "INVALID_INPUT",
			Message: "Invalid product ID",
			Details: "Product ID must be a positive integer",
		})
		return
	}

	mu.RLock()
	product, exists := products[id]
	mu.RUnlock()

	if !exists {
		c.JSON(http.StatusNotFound, ErrorResponse{
			Error:   "NOT_FOUND",
			Message: "Product not found",
			Details: "No product with ID " + strconv.Itoa(id),
		})
		return
	}

	c.JSON(http.StatusOK, product)
}

// addProductDetails handles POST /products/:productId/details
func addProductDetails(c *gin.Context) {
	id, err := strconv.Atoi(c.Param("productId"))
	if err != nil || id < 1 {
		c.JSON(http.StatusBadRequest, ErrorResponse{
			Error:   "INVALID_INPUT",
			Message: "Invalid product ID",
			Details: "Product ID must be a positive integer",
		})
		return
	}

	mu.RLock()
	_, exists := products[id]
	mu.RUnlock()

	if !exists {
		c.JSON(http.StatusNotFound, ErrorResponse{
			Error:   "NOT_FOUND",
			Message: "Product not found",
			Details: "No product with ID " + strconv.Itoa(id),
		})
		return
	}

	var input Product
	if err := c.ShouldBindJSON(&input); err != nil {
		c.JSON(http.StatusBadRequest, ErrorResponse{
			Error:   "INVALID_INPUT",
			Message: "Invalid request body",
			Details: err.Error(),
		})
		return
	}

	if errResp, ok := validateProduct(input); !ok {
		c.JSON(http.StatusBadRequest, errResp)
		return
	}

	mu.Lock()
	products[id] = Product{
		ProductID:    id,
		SKU:          input.SKU,
		Manufacturer: input.Manufacturer,
		CategoryID:   input.CategoryID,
		Weight:       input.Weight,
		SomeOtherID:  input.SomeOtherID,
	}
	mu.Unlock()

	c.Status(http.StatusNoContent)
}

// createProduct handles POST /products (convenience endpoint for creating new products)
func createProduct(c *gin.Context) {
	var input Product
	if err := c.ShouldBindJSON(&input); err != nil {
		c.JSON(http.StatusBadRequest, ErrorResponse{
			Error:   "INVALID_INPUT",
			Message: "Invalid request body",
			Details: err.Error(),
		})
		return
	}

	if errResp, ok := validateProduct(input); !ok {
		c.JSON(http.StatusBadRequest, errResp)
		return
	}

	mu.Lock()
	id := nextID
	nextID++
	input.ProductID = id
	products[id] = input
	mu.Unlock()

	c.JSON(http.StatusCreated, input)
}

// validateProduct checks required fields and constraints from the OpenAPI spec.
func validateProduct(p Product) (ErrorResponse, bool) {
	if p.SKU == "" {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Missing required field", Details: "sku is required"}, false
	}
	if len(p.SKU) > 100 {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Invalid field value", Details: "sku must be at most 100 characters"}, false
	}
	if p.Manufacturer == "" {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Missing required field", Details: "manufacturer is required"}, false
	}
	if len(p.Manufacturer) > 200 {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Invalid field value", Details: "manufacturer must be at most 200 characters"}, false
	}
	if p.CategoryID < 1 {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Invalid field value", Details: "category_id must be >= 1"}, false
	}
	if p.Weight < 0 {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Invalid field value", Details: "weight must be >= 0"}, false
	}
	if p.SomeOtherID < 1 {
		return ErrorResponse{Error: "INVALID_INPUT", Message: "Invalid field value", Details: "some_other_id must be >= 1"}, false
	}
	return ErrorResponse{}, true
}
