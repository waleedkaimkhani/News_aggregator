import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import axios from 'axios';
import App from '../App';

jest.mock('axios');

describe('App Component', () => {
  it('renders loading state initially', () => {
    render(<App />);
    expect(screen.getByText(/Loading clusters.../i)).toBeInTheDocument();
  });

  it('renders clusters after successful API call', async () => {
    axios.get.mockResolvedValueOnce({
      data: [
        {
          id: '1',
          canonical_title: 'Cluster 1',
          canonical_summary: 'Summary 1',
          articles: [
            {
              id: 'a1',
              title: 'Article 1',
              url: 'http://example.com',
              source: { name: 'Source 1' },
              bias_score: { left: 0.7, center: 0.2, right: 0.1 },
              category: 'Politics',
            },
          ],
        },
      ],
    });

    render(<App />);

    await waitFor(() => expect(screen.getByText(/Cluster 1/i)).toBeInTheDocument());
    expect(screen.getByText(/Article 1/i)).toBeInTheDocument();
  });

  it('renders error message on API failure', async () => {
    axios.get.mockRejectedValueOnce(new Error('API Error'));

    render(<App />);

    await waitFor(() => expect(screen.getByText(/Failed to load news/i)).toBeInTheDocument());
  });
});
