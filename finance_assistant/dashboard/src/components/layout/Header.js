import React from 'react';
import { motion } from 'framer-motion';

const Header = () => {
  return (
    <motion.header
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      exit={{ y: -20, opacity: 0 }}
      transition={{ duration: 0.5 }}
      className="bg-white shadow-md px-6 py-4 flex justify-between items-center"
    >
      <div className="flex items-center space-x-4">
        <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center text-white text-xl">
          💰
        </div>
        <h1 className="text-xl font-bold text-gray-800">Personal Finance Assistant</h1>
      </div>
      <nav className="space-x-4">
        <a href="/" className="hover:text-blue-500 transition-colors duration-200">Dashboard</a>
        <a href="/transactions" className="hover:text-blue-500 transition-colors duration-200">Transactions</a>
        <a href="/budgets" className="hover:text-blue-500 transition-colors duration-200">Budgets</a>
        <a href="/goals" className="hover:text-blue-500 transition-colors duration-200">Goals</a>
        <a href="/reports" className="hover:text-blue-500 transition-colors duration-200">Reports</a>
        <a href="/settings" className="hover:text-blue-500 transition-colors duration-200">Settings</a>
      </nav>
    </motion.header>
  );
};

export default Header;