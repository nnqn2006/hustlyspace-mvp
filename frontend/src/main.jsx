import React from 'react';
import { createRoot } from 'react-dom/client';
import App from './App.jsx';
import './styles.css';

// Keep rendering failures visible instead of leaving users with a blank navy page.
class AppErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, errorMessage: '' };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error, info) {
    console.error('Hustlyspace prototype render error:', error, info);
    this.setState({ errorMessage: error?.message || 'Unknown rendering error' });
  }

  render() {
    if (this.state.hasError) {
      return (
        <main className="app-error-fallback">
          <div className="app-error-card">
            <div className="section-kicker">HUSTLYSPACE PROTOTYPE</div>
            <h1>Something went wrong while opening this page.</h1>
            <p>Completed profiles are saved in this browser. Reload the app and try again. If the problem continues, share the diagnostic message below.</p>
            {this.state.errorMessage && <pre className="app-error-detail">{this.state.errorMessage}</pre>}
            <button className="btn btn-coral" onClick={() => window.location.reload()}>Reload app</button>
          </div>
        </main>
      );
    }
    return this.props.children;
  }
}

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <AppErrorBoundary>
      <App />
    </AppErrorBoundary>
  </React.StrictMode>
);
