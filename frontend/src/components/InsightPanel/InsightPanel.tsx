import React from 'react';

import { RobotOutlined } from '@ant-design/icons';
import { Alert, Button, Card, Spin, Typography } from 'antd';

import { useAppDispatch, useAppSelector } from '../../store/hooks';
import { fetchInsight } from '../../store/slices/aiSlice';
import './styles.less';

const { Paragraph, Text } = Typography;

export const InsightPanel: React.FC = () => {
  const dispatch = useAppDispatch();
  const { insight, isLoading, error } = useAppSelector((state) => state.ai);
  const { sessionId } = useAppSelector((state) => state.session);

  const handleAnalyse = () => {
    if (sessionId) {
      dispatch(fetchInsight(sessionId));
    }
  };

  return (
    <Card
      className="insight-panel"
      title={
        <span>
          <RobotOutlined style={{ marginRight: 8 }} />
          AI Production Analysis
        </span>
      }
      extra={
        <Button type="primary" onClick={handleAnalyse} loading={isLoading} disabled={!sessionId || isLoading}>
          {insight ? 'Re-analyse' : 'Analyse Data'}
        </Button>
      }
    >
      {isLoading && (
        <div className="insight-panel__loading">
          <Spin tip="Analysing production data..." />
        </div>
      )}

      {error && !isLoading && <Alert type="error" message={error} showIcon />}

      {insight && !isLoading && (
        <div className="insight-panel__content">
          <Paragraph>{insight.insight_text}</Paragraph>
          <Text type="secondary" className="insight-panel__meta">
            {insight.model}
            {insight.cached && ' · from cache'}
          </Text>
        </div>
      )}

      {!insight && !isLoading && !error && (
        <Text type="secondary">
          Click &quot;Analyse Data&ldquo; to get an AI-generated interpretation of the production data.
        </Text>
      )}
    </Card>
  );
};
