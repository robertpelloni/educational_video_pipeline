import { useState, useCallback, useRef } from 'react';

/**
 * Custom hook to handle API requests to the Python backend with caching.
 */
export const useDataFetch = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [unauthorized, setUnauthorized] = useState(false);
  const cache = useRef(new Map());

  const fetchData = useCallback(async (topic, metadata = {}) => {
    // We construct a cache key based on the topic and serialized metadata
    const cacheKey = `${topic}_${JSON.stringify(metadata)}`;

    // Graceful fallback to cached values to handle network latency or repetitive clicks
    if (cache.current.has(cacheKey)) {
      setData(cache.current.get(cacheKey));
      return;
    }

    setLoading(true);
    setError(null);
    setUnauthorized(false);

    try {
      // The API proxy server (Vite or Nginx) injects a dev Authorization
      // header, but an explicit Phase-7 handshake token (metadata.customToken
      // as "user:password") takes precedence so a refreshed token applies to
      // generate calls without halting background processors.
      const headers = {
        'Content-Type': 'application/json'
      };
      if (metadata.customToken) {
        headers['Authorization'] = `Basic ${btoa(metadata.customToken)}`;
      }
      const response = await fetch('/api/generate', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          topic: topic,
          skip_upload: metadata.skip_upload ?? true,
          style_preset: metadata.style_preset ?? null,
          canvas_format: metadata.canvas_format ?? null,
          platforms: metadata.platforms ?? null,
          global_music_volume_db: metadata.global_music_volume_db ?? null,
          transition_duration: metadata.transition_duration ?? null
        })
      });

      if (response.status === 401) {
        setUnauthorized(true);
        throw new Error('API returned status: 401 Unauthorized — authentication required.');
      }
      if (!response.ok) {
        throw new Error(`API returned status: ${response.status}`);
      }

      const result = await response.json();

      // Store the structured payload in cache and state
      cache.current.set(cacheKey, result);
      setData(result);

    } catch (err) {
      setError(err.message || 'An error occurred during data fetch');
      // If a request fails, we could also fall back to a previously cached value if we wanted to be extremely resilient,
      // but here we just expose the error.
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, loading, error, fetchData, unauthorized, setUnauthorized };
};
