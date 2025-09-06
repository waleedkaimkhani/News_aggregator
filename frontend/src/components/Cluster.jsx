import React from 'react';
import Article from './Article';

export default function Cluster({ cluster }) {
  return (
    <article className="cluster">
      <h2>{cluster.canonical_title}</h2>
      <p>{cluster.canonical_summary}</p>
      <ul className="article-list">
        {cluster.articles.map((article) => (
          <Article key={article.id} article={article} />
        ))}
      </ul>
    </article>
  );
}
