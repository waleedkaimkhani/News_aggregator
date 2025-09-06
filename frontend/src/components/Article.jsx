import React from 'react';

function getDomain(url) {
  try {
    return new URL(url).hostname;
  } catch (e) {
    return '';
  }
}

export default function Article({ article }) {
  const domain = getDomain(article.url);
  const faviconUrl = `https://www.google.com/s2/favicons?domain=${domain}&sz=16`;

  const biasLabel = Object.keys(article.bias_score).reduce((a, b) =>
    article.bias_score[a] > article.bias_score[b] ? a : b
  );

  return (
    <li className="article-list-item">
      <img src={faviconUrl} alt="" className="article-favicon" />
      <span className="article-source-name">{article.source.name}</span>
      <a href={article.url} target="_blank" rel="noreferrer" className="article-title-link">
        {article.title}
      </a>
      <span className="article-category">{article.category}</span>
      <span className="article-bias-score">
        Bias: {biasLabel.charAt(0).toUpperCase() + biasLabel.slice(1)}
      </span>
    </li>
  );
}