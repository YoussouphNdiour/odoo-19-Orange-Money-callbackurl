#!/bin/bash

# Orange Money Payment Module Installation Script
# For Odoo 19.0

set -e  # Exit on error

echo "========================================="
echo "Orange Money Payment Module Installation"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "ℹ $1"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    print_warning "Running as root. It's better to run as odoo user."
fi

# Step 1: Check Python version
echo "Step 1: Checking Python version..."
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_info "Python version: $PYTHON_VERSION"

if python3 -c 'import sys; exit(0 if sys.version_info >= (3, 8) else 1)'; then
    print_success "Python version is compatible (3.8+)"
else
    print_error "Python 3.8+ is required"
    exit 1
fi

# Step 2: Install cryptography library
echo ""
echo "Step 2: Installing required Python libraries..."

if python3 -c "import cryptography" 2>/dev/null; then
    print_success "cryptography library already installed"
else
    print_info "Installing cryptography library..."
    if pip3 install cryptography 2>/dev/null; then
        print_success "cryptography library installed successfully"
    else
        print_warning "Failed to install with pip3, trying pip..."
        if pip install cryptography 2>/dev/null; then
            print_success "cryptography library installed successfully"
        else
            print_error "Failed to install cryptography library"
            print_info "Please install manually: pip3 install cryptography"
            exit 1
        fi
    fi
fi

# Step 3: Verify module structure
echo ""
echo "Step 3: Verifying module structure..."

REQUIRED_FILES=(
    "__init__.py"
    "__manifest__.py"
    "const.py"
    "models/__init__.py"
    "models/payment_provider.py"
    "models/payment_transaction.py"
    "controllers/__init__.py"
    "controllers/main.py"
    "views/payment_provider_views.xml"
    "views/payment_form_templates.xml"
    "data/payment_provider_data.xml"
    "security/ir.model.access.csv"
)

ALL_FILES_PRESENT=true

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        print_success "Found: $file"
    else
        print_error "Missing: $file"
        ALL_FILES_PRESENT=false
    fi
done

if [ "$ALL_FILES_PRESENT" = false ]; then
    print_error "Some required files are missing!"
    exit 1
fi

# Step 4: Check for syntax errors
echo ""
echo "Step 4: Checking Python files for syntax errors..."

PYTHON_FILES=(
    "models/payment_provider.py"
    "models/payment_transaction.py"
    "controllers/main.py"
)

for file in "${PYTHON_FILES[@]}"; do
    if python3 -m py_compile "$file" 2>/dev/null; then
        print_success "No syntax errors in: $file"
    else
        print_error "Syntax error in: $file"
        exit 1
    fi
done

# Step 5: Module ready
echo ""
echo "========================================="
print_success "Module installation preparation complete!"
echo "========================================="
echo ""

print_info "Next steps:"
echo "  1. Restart Odoo: sudo service odoo restart"
echo "  2. Go to Apps → Update Apps List"
echo "  3. Search for 'Orange Money' and click Install"
echo "  4. Configure at: Accounting → Configuration → Payment Providers"
echo ""

print_info "Your credentials:"
echo "  Client ID: 6169a61e-d6bb-48be-b899-0f9dbfe78b05"
echo "  Client Secret: 3e5833e0-3151-449a-800c-4a322d7d268b"
echo "  Merchant Code: 536639"
echo "  Merchant MSISDN: 771233765"
echo "  PIN: 0000 (CHANGE IN PRODUCTION!)"
echo ""

print_info "Documentation:"
echo "  - README.md - User guide"
echo "  - CONFIGURATION.md - Setup guide"
echo "  - MODULE_SUMMARY.md - Technical details"
echo ""

print_warning "Important: Test in sandbox mode first!"
print_warning "Sandbox URL: https://api.sandbox.orange-sonatel.com"
echo ""
