import React, { useEffect, useState } from 'react';
import axios from 'axios';
import Header from './components/Header';
import Cluster from './components/Cluster';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/clusters';
const RETRY_INTERVAL = 5000; // 5 seconds

export default function App() {
  const [clusters, setClusters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [categories, setCategories] = useState(['All']);

  useEffect(() => {
    let retryTimeout;

    const fetchClusters = () => {
      setLoading(true);
      setError(null);
      axios.get(API_URL)
        .then(res => {
          setClusters(res.data);
          setLoading(false);

          const uniqueCategories = ['All', ...new Set(res.data.map(c => c.category).filter(Boolean))];
          setCategories(uniqueCategories);
          console.log("Fetched clusters:", res.data); // Debug: Log fetched clusters
          console.log("Unique categories:", uniqueCategories); // Debug: Log unique categories
        })
        .catch(err => {
          console.error("Failed to fetch clusters:", err);
          setError("Failed to load news. Retrying...");
          setLoading(false);
          retryTimeout = setTimeout(fetchClusters, RETRY_INTERVAL);
        });
    };

    fetchClusters();

    return () => {
      clearTimeout(retryTimeout);
    };
  }, []);

  const filteredClusters = clusters.filter(cluster => {
    console.log(`Comparing: selectedCategory='${selectedCategory}', cluster.category='${cluster.category}'`); // Debug: Log comparison
    return selectedCategory === 'All' || cluster.category === selectedCategory;
  });
  console.log("Filtered clusters:", filteredClusters); // Debug: Log filtered clusters

  return (
    <div className="app">
      <Header />
      <main className="main">
        <div className="categories-tabs">
          {categories.map(category => (
            <button
              key={category}
              className={selectedCategory === category ? 'active' : ''}
              onClick={() => setSelectedCategory(category)}
            >
              {category}
            </button>
          ))}
        </div>
        {loading && <div className="loading">Loading clusters...</div>}
        {error && <div className="error-message">{error}</div>}
        {!loading && !error && filteredClusters.length === 0 && <div className="empty">No clusters yet — try again in a minute.</div>}
        {!loading && !error && filteredClusters.map(c => (
          <Cluster key={c.id} cluster={c} />
        ))}
      </main>
    </div>
  );
}