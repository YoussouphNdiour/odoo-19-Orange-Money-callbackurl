# Orange Money Payment Provider for Odoo

This module integrates Orange Money payment gateway into Odoo for Senegal and West African countries.

## Features

- **Multiple Payment Methods**:
  - QR Code Payment: Generate QR codes for customers to scan and pay
  - Direct Payment: Process payments with customer's phone number

- **Complete Transaction Management**:
  - Real-time transaction status tracking
  - Automatic status updates via webhooks
  - Manual transaction status checking

- **Security**:
  - PIN code encryption using Orange Money's public key
  - OAuth 2.0 authentication
  - Secure webhook validation

- **Administrative Features**:
  - Easy configuration through Odoo interface
  - Test connection button to verify API credentials
  - Detailed transaction logs

## Installation

1. Copy this module to your Odoo addons directory
2. Update the apps list: Settings → Apps → Update Apps List
3. Search for "Orange Money" and install the module

## Configuration

### 1. Get Orange Money API Credentials

Visit [Orange Developer Portal](https://developers.orange-sonatel.com) and:
- Create an account
- Subscribe to Orange Money API
- Get your Client ID and Client Secret
- Get your Merchant Code

### 2. Configure the Payment Provider

1. Go to: **Accounting → Configuration → Payment Providers**
2. Find "Orange Money" and click to configure
3. Fill in the required information:
   - **API Base URL**:
     - Sandbox: `https://api.sandbox.orange-sonatel.com`
     - Production: `https://api.orange-sonatel.com`
   - **Client ID**: Your Orange Money Client ID
   - **Client Secret**: Your Orange Money Client Secret
   - **Merchant Code**: Your 6-digit merchant code
   - **Merchant MSISDN**: Your Orange Money merchant phone number (9 digits)
   - **PIN Code**: Your Orange Money account PIN

4. Click "Test Connection" to verify your credentials
5. Set the provider to "Enabled" and publish it

### 3. Configure Webhook (Production Only)

The webhook URL will be automatically generated and displayed in the configuration:
```
https://yourdomain.com/payment/orange_money/webhook
```

In production, you may need to register this webhook URL with Orange Money support.

## Usage

### For Customers

1. **QR Code Payment**:
   - Select Orange Money as payment method at checkout
   - A QR code will be generated
   - Open Orange Money app on your phone
   - Scan the QR code
   - Confirm the payment with your PIN

2. **Direct Payment**:
   - Select Orange Money (Direct) as payment method
   - Enter your Orange Money phone number
   - You will receive a notification on your phone
   - Confirm the payment with your PIN

### For Merchants

1. View all Orange Money transactions in:
   - **Accounting → Customers → Payments**
   - Filter by "Orange Money" provider

2. Check transaction status:
   - Open a transaction
   - The status will be automatically updated
   - Manual refresh available if needed

3. View transaction details:
   - Orange Money Transaction ID
   - Payment method used
   - QR Code (if applicable)
   - Customer phone number (if applicable)

## Supported Currencies

- XOF (West African CFA Franc)

## Transaction Status

- **Pending**: Transaction initiated, waiting for payment
- **Done**: Payment successful
- **Canceled**: Payment canceled by customer
- **Error**: Payment failed

## Troubleshooting

### Connection Test Fails

1. Verify your Client ID and Client Secret are correct
2. Check that the API Base URL is correct (sandbox vs production)
3. Ensure you have internet connectivity
4. Check Odoo logs for detailed error messages

### Payment Stuck in Pending

1. Manually check transaction status from the transaction form
2. Check if the customer completed the payment in Orange Money app
3. Verify webhook URL is accessible (in production)
4. Check cron job is running (runs every 5 minutes)

### QR Code Not Generated

1. Verify merchant code is correct
2. Check API credentials are valid
3. Ensure sufficient balance in merchant account
4. Check Odoo logs for error details

## Technical Details

### API Endpoints Used

- OAuth Token: `/oauth/v1/token`
- Public Key: `/api/account/v1/publicKeys`
- Cash In: `/api/eWallet/v1/cashins`
- QR Code: `/api/eWallet/v4/qrcode`
- Transaction Status: `/api/eWallet/v1/transactions/{id}/status`

### Cron Jobs

- **Check Pending Transactions**: Runs every 5 minutes to check status of pending transactions

### Security

- PIN codes are encrypted using RSA with Orange Money's public key
- OAuth tokens are cached and automatically refreshed
- All API communications use HTTPS
- Sensitive fields are hidden from non-admin users

## Support

For issues related to:
- **This module**: Contact your Odoo partner or create an issue in your repository
- **Orange Money API**: Contact Orange Money support at partenaires.orangemoney@orange-sonatel.com
- **API Documentation**: Visit https://developers.orange-sonatel.com

## License

LGPL-3

## Credits

Developed for Odoo 19.0
Based on Orange Money API v1.0.0
