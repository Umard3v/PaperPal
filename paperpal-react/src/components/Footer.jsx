import React from 'react';
import { FaCode } from 'react-icons/fa';

const Footer = () => {
  return (
    <footer className="bg-gray-800 text-white py-6 mt-auto">
      <div className="container mx-auto px-4">
        <div className="flex flex-col md:flex-row justify-between items-center">
          <div className="mb-4 md:mb-0">
            <h5 className="text-lg font-semibold mb-2">Research Paper Analysis</h5>
            <p className="text-gray-300 text-sm">
              Automated research paper retrieval, extraction, and organization.
            </p>
          </div>
          <div className="text-center md:text-right">
            <p className="text-gray-300 text-sm flex items-center justify-center md:justify-end">
              <FaCode className="mr-2" />
              Built with React & Tailwind CSS
            </p>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default Footer;