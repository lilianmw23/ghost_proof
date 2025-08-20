// Stripe Configuration
// Replace these with your actual Stripe keys from your Stripe dashboard

export const STRIPE_CONFIG = {
  // Your Stripe publishable key (starts with 'pk_test_' for test mode)
  PUBLISHABLE_KEY: process.env.REACT_APP_STRIPE_PUBLISHABLE_KEY || 'pk_test_your_stripe_publishable_key_here',
  
  // Stripe price IDs for your subscription plans
  // You need to create these in your Stripe dashboard
  PRICE_IDS: {
    basic: "price_1Rw9E82Ff9ohHHLP7DHO8Ixs",
    premium: "price_1Rw9Eu2Ff9ohHHLPnggk8O9X"
  },
  
  // API endpoints
  API_ENDPOINTS: {
    CREATE_CHECKOUT_SESSION: '/create-checkout-session',
    CREATE_PAYMENT_INTENT: '/create-payment-intENT',
    VERIFY_PAYMENT: '/verify-payment'
  }
};

// Stripe Elements configuration
export const STRIPE_ELEMENTS_CONFIG = {
  appearance: {
    theme: 'stripe',
    variables: {
      colorPrimary: '#3b82f6',
      colorBackground: '#ffffff',
      colorText: '#1f2937',
      colorDanger: '#ef4444',
      fontFamily: 'Inter, system-ui, sans-serif',
      spacingUnit: '4px',
      borderRadius: '8px',
    },
  },
};

export default STRIPE_CONFIG; 