import React from 'react';
import { createRoot } from 'react-dom/client';
import { createApp } from './app.js';
import './style.css';
createRoot(document.getElementById('root')!).render(React.createElement(createApp(React)));
