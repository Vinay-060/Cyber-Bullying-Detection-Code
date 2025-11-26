# Design Document: Comment Reply Enhancement

## Overview

This design enhances the existing comment system to provide a fully functional nested reply feature with improved UI/UX. The backend already supports nested comments through the `parent_id` field in the Comment model, so this enhancement focuses on:

1. Frontend improvements for reply UI/UX
2. Enhanced reply functionality (collapse/expand, reply counts)
3. Updated toxicity keyword detection to include "shit" and "worse" as low-level keywords
4. Ensuring all moderation rules apply consistently to replies

## Architecture

### Current System Analysis

**Backend (Already Implemented):**
- `Comment` model has `parent_id` field for nested comments
- `/add_comment` endpoint accepts `parent_id` parameter
- Toxicity analysis is performed on all comments
- Reputation system applies penalties for toxic content

**Frontend (Needs Enhancement):**
- Basic reply UI exists in `post_detail.html`
- Reply submission works but lacks polish
- No collapse/expand functionality
- No reply count display
- Missing reply buttons on nested replies
- Feed page doesn't show reply functionality

### Component Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Comment System                           │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  Backend Layer   │         │  Frontend Layer  │          │
│  │                  │         │                  │          │
│  │ • comments.py    │◄────────┤ • main.js        │          │
│  │ • models.py      │         │ • post_detail    │          │
│  │ • reputation     │         │ • feed.html      │          │
│  └──────────────────┘         └──────────────────┘          │
│           │                            │                     │
│           ▼                            ▼                     │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │ Toxicity         │         │ Reply UI         │          │
│  │ Detection        │         │ Components       │          │
│  │                  │         │                  │          │
│  │ • Enhanced       │         │ • Reply buttons  │          │
│  │   Analyzer       │         │ • Collapse/      │          │
│  │ • Fallback       │         │   Expand         │          │
│  │   Keywords       │         │ • Reply counts   │          │
│  └──────────────────┘         └──────────────────┘          │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

## Components and Interfaces

### 1. Backend Enhancements

#### 1.1 Toxicity Keyword Updates (`comments.py`)

**Location:** `fallback_sentiment_analysis()` function

**Changes:**
- Add "shit" to `low_keywords` list
- Add "worse" to `low_keywords` list

**Rationale:** These common profanity words should be detected as low-level toxicity to maintain community standards.

#### 1.2 Comment Query Enhancement

**Current State:** Comments are queried but reply relationships need better handling

**Enhancement:** Ensure the view functions properly load nested replies with all required data

### 2. Frontend Enhancements

#### 2.1 Reply UI Components (`templates/post_detail.html`)

**Enhancements Needed:**

1. **Reply Buttons on Nested Comments**
   - Add reply buttons to reply comments (not just parent comments)
   - Allow unlimited nesting depth

2. **Reply Count Display**
   - Show count of replies next to each comment
   - Format: "X replies" or "1 reply"
   - Only show if count > 0

3. **Collapse/Expand Functionality**
   - Add toggle button when replies exist
   - Default state: expanded
   - Visual indicator: "▼" (expanded) / "▶" (collapsed)

4. **Visual Hierarchy**
   - Maintain consistent indentation (32px per level)
   - Use border-left to show thread connection
   - Different background colors for depth levels

5. **Delete Functionality for Replies**
   - Show delete button on user's own replies
   - Same confirmation dialog as parent comments

6. **Toxicity Badges on Replies**
   - Display toxicity indicators on reply comments
   - Same visual style as parent comments

#### 2.2 JavaScript Enhancements (`static/js/main.js`)

**New Functions:**

1. **`toggleReplies(commentId)`**
   - Collapse/expand reply threads
   - Update toggle button icon
   - Store state in memory (session-based)

2. **`addReplyToDOM(parentElement, replyData)`**
   - Dynamically add new replies without page reload
   - Apply proper styling and nesting
   - Attach event listeners

3. **`updateReplyCount(commentId, delta)`**
   - Update reply count display
   - Handle singular/plural text

4. **Enhanced `handleReplySubmit()`**
   - Add reply without page reload
   - Update UI dynamically
   - Show success feedback

**Event Handlers:**
- Reply button clicks (including nested replies)
- Cancel button clicks
- Collapse/expand toggle clicks
- Delete reply confirmations

#### 2.3 Feed Page Updates (`templates/feed.html`)

**Enhancements:**
- Show reply count in comment preview
- Add "View conversation" link for comments with replies
- Display first reply in preview (optional)

## Data Models

### Comment Model (No Changes Required)

The existing Comment model already supports all required functionality:

```python
class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    content = db.Column(db.Text, nullable=False)
    toxicity_score = db.Column(db.Float, default=0.0)
    sentiment = db.Column(db.String(20), default='neutral')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), 
                             lazy='dynamic', cascade='all, delete-orphan')
```

**Key Features:**
- `parent_id`: Links reply to parent comment
- `replies`: Dynamic relationship for querying replies
- Cascade delete: Deleting a comment deletes all its replies

### API Response Structure

**Enhanced Comment Data Structure:**

```json
{
  "id": 123,
  "content": "This is a comment",
  "author": "username",
  "author_reputation": 8.5,
  "author_id": 45,
  "sentiment": "clean",
  "toxicity_score": 0.0,
  "parent_id": null,
  "created_at": "2025-11-11T10:30:00",
  "reply_count": 3,
  "replies": [
    {
      "id": 124,
      "content": "This is a reply",
      "author": "another_user",
      "author_reputation": 7.2,
      "author_id": 67,
      "sentiment": "low",
      "toxicity_score": 0.4,
      "parent_id": 123,
      "created_at": "2025-11-11T10:35:00",
      "reply_count": 0,
      "replies": []
    }
  ]
}
```

## Error Handling

### Frontend Error Scenarios

1. **Reply Submission Fails**
   - Display error notification
   - Keep reply form open with content preserved
   - Show specific error message from backend

2. **Network Error**
   - Show "Connection error" message
   - Provide retry option
   - Don't clear user's typed content

3. **Blocked Comment (Low Reputation)**
   - Show dramatic blocked animation (existing)
   - Clear input field
   - Disable temporarily

4. **Comment/Reply Not Found**
   - Handle gracefully if parent comment is deleted
   - Show "Comment no longer available" message

### Backend Error Scenarios

1. **Parent Comment Doesn't Exist**
   - Return 404 error
   - Message: "Parent comment not found"

2. **Invalid parent_id**
   - Validate parent_id references a comment on the same post
   - Prevent cross-post reply attempts

3. **Circular References**
   - Database constraints prevent this
   - Self-referencing foreign key handles it

## Testing Strategy

### Unit Tests (Optional)

1. **Toxicity Detection Tests**
   - Test "shit" detected as low toxicity
   - Test "worse" detected as low toxicity
   - Test combined with other keywords
   - Test case sensitivity

2. **Comment Model Tests**
   - Test nested reply creation
   - Test cascade deletion
   - Test reply count calculation

### Integration Tests (Optional)

1. **Reply Submission Flow**
   - Submit reply to parent comment
   - Submit reply to reply (nested)
   - Verify toxicity analysis runs
   - Verify reputation updates

2. **UI Interaction Tests**
   - Test collapse/expand functionality
   - Test reply form show/hide
   - Test dynamic reply addition

### Manual Testing Checklist

1. **Reply Functionality**
   - [ ] Click reply on parent comment
   - [ ] Submit reply successfully
   - [ ] Reply appears in correct location
   - [ ] Click reply on a reply comment
   - [ ] Submit nested reply
   - [ ] Verify unlimited nesting works

2. **Collapse/Expand**
   - [ ] Collapse button appears when replies exist
   - [ ] Click collapse hides replies
   - [ ] Click expand shows replies
   - [ ] State persists during session

3. **Reply Counts**
   - [ ] Count displays correctly
   - [ ] Count updates when reply added
   - [ ] Singular/plural text correct
   - [ ] No count shown when zero replies

4. **Toxicity Detection**
   - [ ] Comment with "shit" marked as low toxicity
   - [ ] Comment with "worse" marked as low toxicity
   - [ ] Reputation penalty applied (1.0 points)
   - [ ] Toxicity badge displays on reply

5. **Delete Functionality**
   - [ ] Delete button shows on own replies
   - [ ] Confirmation dialog appears
   - [ ] Reply deleted successfully
   - [ ] Reply count updates

6. **Moderation Rules**
   - [ ] Low reputation blocks replies
   - [ ] Intensive toxicity blocked (rep < 5.0)
   - [ ] Reputation penalties apply to replies
   - [ ] Same rules as parent comments

## Implementation Notes

### CSS Styling

**Reply Thread Styling:**
```css
.replies-container {
  margin-left: 32px;
  margin-top: 12px;
  border-left: 2px solid #dbdbdb;
  padding-left: 12px;
}

.reply-comment {
  margin-bottom: 12px;
  padding: 8px;
  background: #ffffff;
  border-radius: 6px;
}

.collapse-toggle {
  background: none;
  border: none;
  color: #8e8e8e;
  font-size: 12px;
  cursor: pointer;
  padding: 4px 8px;
  margin-top: 8px;
}

.reply-count {
  font-size: 12px;
  color: #8e8e8e;
  margin-left: 8px;
}
```

### Performance Considerations

1. **Lazy Loading (Future Enhancement)**
   - Currently load all replies on page load
   - For posts with many replies, consider pagination
   - Load replies on-demand when expanded

2. **DOM Manipulation**
   - Use document fragments for batch insertions
   - Minimize reflows and repaints
   - Cache DOM queries

3. **Event Delegation**
   - Use event delegation for dynamically added elements
   - Attach listeners to parent containers
   - Reduce memory footprint

### Accessibility

1. **Keyboard Navigation**
   - Ensure reply buttons are keyboard accessible
   - Tab order follows visual hierarchy
   - Enter key submits reply forms

2. **Screen Readers**
   - Add ARIA labels to reply buttons
   - Announce reply count changes
   - Describe collapse/expand state

3. **Visual Indicators**
   - Sufficient color contrast for toxicity badges
   - Clear focus indicators
   - Visual hierarchy through indentation

## Migration and Deployment

### Database Migration

**Not Required** - The Comment model already has all necessary fields.

### Deployment Steps

1. Update `comments.py` with new toxicity keywords
2. Update `templates/post_detail.html` with enhanced UI
3. Update `templates/feed.html` with reply count display
4. Update `static/js/main.js` with new functionality
5. Test thoroughly in development environment
6. Deploy to production
7. Monitor for errors and user feedback

### Rollback Plan

If issues arise:
1. Revert frontend changes (templates and JS)
2. Backend toxicity changes are non-breaking
3. Database schema unchanged, no migration rollback needed

## Future Enhancements

1. **Threaded Conversations**
   - Visual lines connecting replies to parents
   - "View thread" to see isolated conversation

2. **Reply Notifications**
   - Notify users when someone replies to their comment
   - Email or in-app notifications

3. **Reply Sorting**
   - Sort by newest/oldest
   - Sort by reputation score
   - Highlight replies from post author

4. **Reply Reactions**
   - Like/upvote replies
   - Emoji reactions
   - Most helpful reply indicator

5. **Advanced Moderation**
   - Report reply functionality
   - Admin tools for bulk reply management
   - Auto-hide replies from low-reputation users
