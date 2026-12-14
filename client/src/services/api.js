

const API_BASE_URL = "https://medibridge-api-mkbp.onrender.com/api/";

const apiRequest = async (endpoint, options = {}) => {
  const token = localStorage.getItem("token");

  const headers = {
    ...options.headers,
  };

  if (token) {
    headers.Authorization = `Token ${token}`;
  }

  if (options.body) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.error || JSON.stringify(data) || "Something went wrong."
    );
  }

  return data;
};

// Authentication
export const registerUser = (userData) =>
  apiRequest("accounts/register/", {
    method: "POST",
    body: JSON.stringify(userData),
  });

export const loginUser = async (credentials) => {
  const data = await apiRequest("accounts/login/", {
    method: "POST",
    body: JSON.stringify(credentials),
  });

  localStorage.setItem("token", data.token);

  return data;
};

export const logoutUser = () => {
  localStorage.removeItem("token");
};

// Current user
export const getCurrentUser = () =>
  apiRequest("accounts/me/");

// Facilities
export const getFacilities = () =>
  apiRequest("facilities/");

// Inventory
export const getInventory = () =>
  apiRequest("inventory/");

export const getAvailableInventory = () =>
  apiRequest("inventory/available/");

export const createInventoryItem = (itemData) =>
  apiRequest("inventory/", {
    method: "POST",
    body: JSON.stringify(itemData),
  });

// Supply requests
export const getRequests = () =>
  apiRequest("requests/");

export const createSupplyRequest = (requestData) =>
  apiRequest("requests/", {
    method: "POST",
    body: JSON.stringify(requestData),
  });

export const decideSupplyRequest = (requestId, decision) =>
  apiRequest(`requests/${requestId}/decision/`, {
    method: "POST",
    body: JSON.stringify({ decision }),
  });

// Transfers
export const getTransfers = () =>
  apiRequest("transfers/");

export const createTransfer = (requestId, transportCost = 0) =>
  apiRequest("transfers/create/", {
    method: "POST",
    body: JSON.stringify({
      supply_request: requestId,
      transport_cost: transportCost,
    }),
  });

export const updateTransferStatus = (transferId, status) =>
  apiRequest(`transfers/${transferId}/status/`, {
    method: "POST",
    body: JSON.stringify({ status }),
  });

// M-Pesa transport payments
export const initiateTransportPayment = (transferId, phoneNumber) =>
  apiRequest(`transfers/${transferId}/pay/`, {
    method: "POST",
    body: JSON.stringify({ phone_number: phoneNumber }),
  });

export const getTransportPaymentStatus = (transferId) =>
  apiRequest(`transfers/${transferId}/payment-status/`);
