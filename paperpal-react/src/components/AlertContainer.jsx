import React from 'react';
import { 
  FaCheckCircle, 
  FaExclamationTriangle, 
  FaInfoCircle, 
  FaTimes 
} from 'react-icons/fa';
import { useAlerts } from '../context/AlertContext';

const Alert = ({ alert, onClose }) => {
  const getAlertIcon = (type) => {
    switch (type) {
      case 'success':
        return <FaCheckCircle className="text-green-500" />;
      case 'warning':
        return <FaExclamationTriangle className="text-yellow-500" />;
      case 'error':
        return <FaExclamationTriangle className="text-red-500" />;
      default:
        return <FaInfoCircle className="text-blue-500" />;
    }
  };

  const getAlertClasses = (type) => {
    switch (type) {
      case 'success':
        return 'bg-green-50 border-green-200 text-green-800';
      case 'warning':
        return 'bg-yellow-50 border-yellow-200 text-yellow-800';
      case 'error':
        return 'bg-red-50 border-red-200 text-red-800';
      default:
        return 'bg-blue-50 border-blue-200 text-blue-800';
    }
  };

  return (
    <div className={`alert border rounded-lg p-4 mb-3 flex items-start space-x-3 ${getAlertClasses(alert.type)}`}>
      {getAlertIcon(alert.type)}
      <div className="flex-1">
        <div dangerouslySetInnerHTML={{ __html: alert.message }} />
      </div>
      <button
        onClick={() => onClose(alert.id)}
        className="text-gray-400 hover:text-gray-600 transition-colors"
      >
        <FaTimes />
      </button>
    </div>
  );
};

const AlertContainer = () => {
  const { alerts, removeAlert } = useAlerts();

  if (!alerts || alerts.length === 0) {
    return null;
  }

  return (
    <div className="container mx-auto px-4 py-4">
      {alerts.map((alert) => (
        <Alert
          key={alert.id}
          alert={alert}
          onClose={removeAlert}
        />
      ))}
    </div>
  );
};

export default AlertContainer;