/**
 * AI Insights slice
 */
import { type PayloadAction, createAsyncThunk, createSlice } from '@reduxjs/toolkit';

import { apiService } from '../../services/api';
import type { InsightResponse } from '../../types/api.types';
import { deleteSession, resetSession } from './sessionSlice';

interface AiState {
  insight: InsightResponse | null;
  isLoading: boolean;
  error: string | null;
}

const initialState: AiState = {
  insight: null,
  isLoading: false,
  error: null,
};

export const fetchInsight = createAsyncThunk<InsightResponse, string>(
  'ai/fetchInsight',
  async (sessionId, { rejectWithValue }) => {
    try {
      return await apiService.getInsight(sessionId);
    } catch (err) {
      return rejectWithValue(err instanceof Error ? err.message : 'Failed to get insight');
    }
  }
);

const aiSlice = createSlice({
  name: 'ai',
  initialState,
  reducers: {
    clearInsight: (state) => {
      state.insight = null;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInsight.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(fetchInsight.fulfilled, (state, action: PayloadAction<InsightResponse>) => {
        state.isLoading = false;
        state.insight = action.payload;
      })
      .addCase(fetchInsight.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.payload as string;
      })
      .addCase(resetSession, (state) => {
        state.insight = null;
        state.error = null;
      })
      .addCase(deleteSession.fulfilled, (state) => {
        state.insight = null;
        state.error = null;
      });
  },
});

export const { clearInsight } = aiSlice.actions;
export default aiSlice.reducer;
