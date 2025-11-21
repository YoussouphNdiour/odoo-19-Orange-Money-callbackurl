# Orange Money Configuration Guide

## Your API Credentials

Based on the information you provided, here are your Orange Money API credentials:

### API Credentials
- **Client ID**: `6169a61e-d6bb-48be-b899-0f9dbfe78b05`
- **Client Secret**: `3e5833e0-3151-449a-800c-4a322d7d268b`

### Merchant Information
- **Merchant Code**: `536639`
- **Merchant Number**: `771233765`
- **PIN Code**: `0000` (Default - **IMPORTANT: Change this in production!**)

### API Endpoints
- **Sandbox**: `https://api.sandbox.orange-sonatel.com` (for testing)
- **Production**: `https://api.orange-sonatel.com` (for live transactions)

---

## Quick Setup Steps

### 1. Install the Module

1. Copy the `payment_orange_money` folder to your Odoo addons directory
2. Restart Odoo server
3. Go to **Apps** and click **Update Apps List**
4. Search for "Orange Money" and click **Install**

### 2. Configure the Payment Provider

1. Go to: **Accounting → Configuration → Payment Providers**
2. Find "Orange Money" in the list and open it
3. Fill in the configuration:

   ```
   State: Test Mode (for testing) or Enabled (for production)

   API Base URL: https://api.sandbox.orange-sonatel.com

   Client ID: 6169a61e-d6bb-48be-b899-0f9dbfe78b05

   Client Secret: 3e5833e0-3151-449a-800c-4a322d7d268b

   Merchant Code: 536639

   Merchant MSISDN: 771233765

   PIN Code: 0000
   ```

4. Click **Test Connection** to verify the configuration
5. If successful, you should see "Connection Successful"
6. Check the "Published" checkbox to make it available to customers

### 3. Test the Integration

#### Option A: Test with QR Code Payment

1. Create a test sale order or invoice
2. Click "Register Payment" or go to checkout
3. Select "Orange Money" as payment method
4. A QR code will be generated
5. Use the Orange Money app to scan and complete payment

#### Option B: Test with Direct Payment

1. Same as above, but select "Orange Money Direct"
2. Enter a test Orange Money number (e.g., 771233765)
3. The system will initiate a direct payment request

### 4. Verify Transaction

1. Go to: **Accounting → Customers → Payments**
2. Filter by "Orange Money"
3. Check transaction status and details

---

## Testing with Postman

You've provided a Postman collection link. To test the API directly:

1. Import the collection from: https://web.postman.co/workspace/4cc6a287-268a-4ef4-8da0-42ab754db446/collection/31051860-08a68365-b2a3-4ee0-8ee2-b15b4f0b77dd

2. Set up environment variables:
   ```
   client_id: 6169a61e-d6bb-48be-b899-0f9dbfe78b05
   client_secret: 3e5833e0-3151-449a-800c-4a322d7d268b
   base_url: https://api.sandbox.orange-sonatel.com
   merchant_code: 536639
   merchant_msisdn: 771233765
   pin_code: 0000
   ```

3. First, get an access token:
   - POST `/oauth/v1/token`
   - Body: `grant_type=client_credentials&client_id={{client_id}}&client_secret={{client_secret}}`

4. Then test other endpoints with the Bearer token

---

## Test Numbers (Sandbox)

For sandbox testing, Orange Money provides test numbers. You can get them via the API:

**GET** `/api/assignments/v1/partner/sim-cards?nbCustomers=2&nbRetailers=1`

This will return test phone numbers with their PINs that you can use for testing.

---

## Security Notes

### ⚠️ IMPORTANT - Before Going to Production:

1. **Change the Default PIN**: The PIN `0000` is a default and should be changed immediately
2. **Secure Your Credentials**: Never commit API credentials to version control
3. **Use Environment Variables**: Store credentials in Odoo's system parameters or environment variables
4. **Enable HTTPS**: Ensure your Odoo instance uses HTTPS in production
5. **Register Webhook**: Contact Orange Money support to register your webhook URL

### Production Checklist:

- [ ] Change default PIN code
- [ ] Update API Base URL to production: `https://api.orange-sonatel.com`
- [ ] Test with real Orange Money accounts
- [ ] Register webhook URL with Orange Money
- [ ] Enable proper logging and monitoring
- [ ] Set up backup and failover procedures
- [ ] Verify all transactions in a test environment first

---

## Webhook URL

Your webhook URL (to be registered with Orange Money):

```
https://yourodoodomain.com/payment/orange_money/webhook
```

**Note**: Replace `yourodoodomain.com` with your actual Odoo domain.

---

## Supported Operations

✅ **Cash In**: Transfer money from merchant to customer
✅ **Merchant Payment**: Accept payments via QR code
✅ **Transaction Status**: Check payment status
✅ **Balance Inquiry**: Check account balance
✅ **Webhook Notifications**: Receive real-time payment updates

---

## Troubleshooting

### Connection Test Fails

**Error**: "Failed to authenticate with Orange Money API"
- ✅ Verify Client ID and Client Secret are correct
- ✅ Check API Base URL (sandbox vs production)
- ✅ Ensure internet connectivity
- ✅ Check Odoo logs: Settings → Technical → Logging

### Invalid PIN Error

**Error**: "Invalid PIN code"
- ✅ Verify PIN is correct: `0000` for testing
- ✅ In production, use your actual Orange Money PIN
- ✅ Check if account is blocked (too many failed attempts)

### Transaction Stuck in Pending

**Possible causes**:
- Customer didn't complete payment
- Network issues
- Webhook not received

**Solutions**:
- Wait a few minutes (auto-check runs every 5 minutes)
- Manually refresh transaction status
- Check cron jobs are running: Settings → Technical → Automation → Scheduled Actions

---

## Support & Resources

- **Orange Money API Docs**: https://developers.orange-sonatel.com
- **Email Support**: partenaires.orangemoney@orange-sonatel.com
- **Module README**: See README.md in module folder
- **Postman Collection**: Your provided link

---

## Next Steps

1. ✅ Install and configure the module (use the credentials above)
2. ✅ Test connection
3. ✅ Test a transaction in sandbox mode
4. ✅ Review logs and verify everything works
5. ✅ When ready, switch to production mode

**Good luck with your Orange Money integration! 🎉**
