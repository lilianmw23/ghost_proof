# Stripe Integration Guide for JobFinder AI

This guide will help you set up Stripe payment processing for the JobFinder AI application.

## 🚀 Quick Start

### 1. Create a Stripe Account
- Go to [stripe.com](https://stripe.com) and create an account
- Complete your business verification
- Get your API keys from the Stripe Dashboard

### 2. Set Up Environment Variables

Create a `.env` file in the `backend` directory:

```bash
# Stripe Configuration
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key_here
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key_here

# Other configurations...
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=sqlite:///ghost_proof_ai.db
```

### 3. Create Stripe Products and Prices

In your Stripe Dashboard, create the following products:

#### Basic Plan
- **Product Name**: Basic Plan
- **Price**: $29.99/month
- **Billing**: Recurring (monthly)
- **Price ID**: Copy this ID (starts with `price_`)

#### Premium Plan
- **Product Name**: Premium Plan
- **Price**: $99.99/month
- **Billing**: Recurring (monthly)
- **Price ID**: Copy this ID (starts with `price_`)

#### Enterprise Plan
- **Product Name**: Enterprise Plan
- **Price**: $299.99/month
- **Billing**: Recurring (monthly)
- **Price ID**: Copy this ID (starts with `price_`)

### 4. Update Frontend Configuration

Update `frontend/src/config/stripe.ts` with your actual price IDs:

```typescript
export const STRIPE_CONFIG = {
  PUBLISHABLE_KEY: 'pk_test_your_actual_publishable_key',
  PRICE_IDS: {
    BASIC: 'price_your_actual_basic_price_id',
    PREMIUM: 'price_your_actual_premium_price_id',
    ENTERPRISE: 'price_your_actual_enterprise_price_id'
  },
  // ... rest of config
};
```

### 5. Update SubscribePage

Update the `stripePriceId` in `frontend/src/pages/SubscribePage.tsx`:

```typescript
const plans: Record<string, PricingPlan> = {
  basic: {
    // ... other properties
    stripePriceId: "price_your_actual_basic_price_id", // Replace with actual ID
  },
  premium: {
    // ... other properties
    stripePriceId: "price_your_actual_premium_price_id", // Replace with actual ID
  },
  enterprise: {
    // ... other properties
    stripePriceId: "price_your_actual_enterprise_price_id", // Replace with actual ID
  }
};
```

## 🔧 Backend Setup

### 1. Install Stripe Python Library

The Stripe library is already included in the requirements, but if you need to install it:

```bash
cd backend
pip install stripe
```

### 2. Verify Payment Service

The `PaymentService` class in `backend/services/payment_service.py` is already set up with:
- Payment intent creation
- Subscription creation
- Customer management
- Checkout session creation

### 3. API Endpoints

The following endpoints are already available:
- `POST /create-payment-intent` - For one-time payments
- `POST /create-checkout-session` - For subscription checkout

## 🎯 Frontend Integration

### 1. Payment Flow

1. User fills out the subscription form
2. Clicks "Proceed to Payment"
3. Account is created in your system
4. Stripe checkout session is created
5. User is redirected to Stripe Checkout
6. After payment, user is redirected to success page

### 2. Error Handling

The frontend includes comprehensive error handling:
- Form validation
- API error handling
- Payment processing errors
- User-friendly error messages

### 3. Success Page

After successful payment, users are redirected to `/payment-success` with:
- Payment confirmation details
- Next steps guidance
- Links to dashboard and job posting

## 🔒 Security Considerations

### 1. API Keys
- Never expose your Stripe secret key in frontend code
- Use environment variables for sensitive data
- Keep your secret key secure and rotate regularly

### 2. Webhook Verification
- Implement webhook verification for production
- Verify payment success on your backend
- Handle failed payments gracefully

### 3. Customer Data
- Store only necessary customer information
- Follow GDPR and privacy regulations
- Implement proper data retention policies

## 🧪 Testing

### 1. Test Cards

Use these test card numbers in Stripe test mode:

- **Visa**: 4242 4242 4242 4242
- **Mastercard**: 5555 5555 5555 4444
- **American Express**: 3782 822463 10005

### 2. Test Scenarios
- Successful payment
- Failed payment
- Insufficient funds
- Expired card
- 3D Secure authentication

## 🚀 Production Deployment

### 1. Switch to Live Keys
- Replace test keys with live keys
- Update webhook endpoints
- Test thoroughly in live mode

### 2. Monitoring
- Set up Stripe Dashboard alerts
- Monitor payment success rates
- Track subscription metrics

### 3. Compliance
- Ensure PCI compliance
- Follow local payment regulations
- Implement proper error logging

## 📱 Mobile Optimization

The payment flow is optimized for mobile devices:
- Responsive design
- Touch-friendly buttons
- Mobile-optimized forms
- Fast loading times

## 🔄 Webhook Setup (Recommended for Production)

### 1. Create Webhook Endpoint

Add this to your backend:

```python
@app.post("/stripe-webhook")
async def stripe_webhook(request: Request):
    payload = await request.body()
    sig_header = request.headers.get('stripe-signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, os.getenv("STRIPE_WEBHOOK_SECRET")
        )
        
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            # Handle successful payment
            await handle_successful_payment(session)
            
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
```

### 2. Configure Webhook in Stripe Dashboard
- Go to Stripe Dashboard > Webhooks
- Add endpoint: `https://yourdomain.com/stripe-webhook`
- Select events: `checkout.session.completed`
- Copy webhook signing secret

## 🆘 Troubleshooting

### Common Issues

1. **"Stripe not configured" error**
   - Check your environment variables
   - Verify Stripe API key is correct
   - Restart your backend server

2. **Payment fails**
   - Check Stripe Dashboard for error details
   - Verify test card numbers
   - Check network connectivity

3. **Checkout session not created**
   - Verify price IDs are correct
   - Check success/cancel URLs
   - Ensure Stripe account is active

### Debug Mode

Enable debug logging in your backend:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📞 Support

- **Stripe Documentation**: [stripe.com/docs](https://stripe.com/docs)
- **Stripe Support**: Available in your Stripe Dashboard
- **Application Issues**: Check the backend logs and frontend console

## 🎉 Next Steps

After setting up Stripe:

1. Test the complete payment flow
2. Set up webhook handling
3. Implement subscription management
4. Add payment analytics
5. Set up automated billing
6. Implement refund handling

---

**Note**: This integration uses Stripe Checkout for simplicity and security. For more advanced features, consider implementing Stripe Elements for custom payment forms. 