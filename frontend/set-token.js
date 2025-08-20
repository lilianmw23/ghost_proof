// Simple script to set the authentication token for testing
// Run this in the browser console on the dashboard page

const token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6InRlc3QzQGV4YW1wbGUuY29tIiwiZXhwIjoxNzU0NzY3NjY4LCJ0cmlhbCI6dHJ1ZSwidmFsaWRhdGlvbnNfcmVtYWluaW5nIjo1fQ._Z3bqBf3NLnYafa3bGmpQ0CYUSd4ESZythYG4ts2Ry8";

// Set the token in localStorage
localStorage.setItem('trialToken', token);

console.log('Token set successfully!');
console.log('Now refresh the dashboard page to see your validation data.');

// You can also run this directly in the browser console:
// localStorage.setItem('trialToken', 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJlbWFpbCI6InRlc3QzQGV4YW1wbGUuY29tIiwiZXhwIjoxNzU0NzY3NjY4LCJ0cmlhbCI6dHJ1ZSwidmFsaWRhdGlvbnNfcmVtYWluaW5nIjo1fQ._Z3bqBf3NLnYafa3bGmpQ0CYUSd4ESZythYG4ts2Ry8'); 