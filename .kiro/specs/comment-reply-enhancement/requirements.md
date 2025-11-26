# Requirements Document

## Introduction

This feature enhances the existing comment system to fully support multiple replies to a single comment with improved UI/UX. While the backend already supports nested comments through the `parent_id` field, the system needs frontend improvements and additional functionality to make comment threading intuitive and user-friendly.

## Glossary

- **Comment System**: The application component that manages user comments on posts
- **Parent Comment**: A top-level comment directly on a post (parent_id is NULL)
- **Reply Comment**: A comment that responds to another comment (parent_id references another comment)
- **Comment Thread**: A parent comment and all its nested replies
- **Reply UI**: User interface elements for creating and displaying replies to comments
- **Comment Author**: The user who created a specific comment

## Requirements

### Requirement 1

**User Story:** As a user, I want to reply to any comment multiple times, so that I can have ongoing conversations within comment threads

#### Acceptance Criteria

1. WHEN a user views a comment, THE Comment System SHALL display a "Reply" button or link for that comment
2. WHEN a user clicks the "Reply" button on a comment, THE Comment System SHALL display a reply input field directly below that comment
3. WHEN a user submits a reply to a comment, THE Comment System SHALL create a new comment with the parent_id set to the target comment's id
4. THE Comment System SHALL allow unlimited replies to any single comment
5. WHEN multiple users reply to the same comment, THE Comment System SHALL display all replies in chronological order

### Requirement 2

**User Story:** As a user, I want to see which comment is being replied to, so that I can follow conversation threads easily

#### Acceptance Criteria

1. WHEN viewing replies, THE Comment System SHALL visually indent reply comments to distinguish them from parent comments
2. WHEN viewing a reply, THE Comment System SHALL display a visual indicator showing the parent-child relationship
3. WHEN a user clicks "Reply" on a comment, THE Comment System SHALL display the parent comment author's username in the reply input area
4. THE Comment System SHALL maintain visual hierarchy with consistent indentation for all reply levels

### Requirement 3

**User Story:** As a user, I want to cancel a reply action, so that I can change my mind without submitting

#### Acceptance Criteria

1. WHEN a reply input field is displayed, THE Comment System SHALL provide a "Cancel" button
2. WHEN a user clicks the "Cancel" button, THE Comment System SHALL hide the reply input field
3. WHEN a user clicks "Reply" on a different comment, THE Comment System SHALL close any previously opened reply input fields
4. THE Comment System SHALL preserve any typed content if the user reopens the same reply field within the same page session

### Requirement 4

**User Story:** As a user, I want to see reply counts on comments, so that I know which comments have active discussions

#### Acceptance Criteria

1. WHEN a comment has one or more replies, THE Comment System SHALL display the number of replies next to the comment
2. THE Comment System SHALL update the reply count in real-time when new replies are added
3. WHEN a comment has zero replies, THE Comment System SHALL not display a reply count indicator
4. THE Comment System SHALL include the reply count in the comment data structure returned by the API

### Requirement 5

**User Story:** As a user, I want to collapse and expand reply threads, so that I can focus on the conversations I'm interested in

#### Acceptance Criteria

1. WHEN a comment has replies, THE Comment System SHALL display a collapse/expand toggle button
2. WHEN a user clicks the collapse button, THE Comment System SHALL hide all replies to that comment
3. WHEN a user clicks the expand button, THE Comment System SHALL show all replies to that comment
4. THE Comment System SHALL remember the collapsed/expanded state while the user remains on the page
5. WHEN a page loads, THE Comment System SHALL display all reply threads in the expanded state by default

### Requirement 6

**User Story:** As a comment author, I want to delete my replies, so that I can remove content I no longer want visible

#### Acceptance Criteria

1. WHEN a user views their own reply comment, THE Comment System SHALL display a delete option
2. WHEN a user deletes a reply comment, THE Comment System SHALL remove the reply from the thread
3. WHEN a reply is deleted, THE Comment System SHALL update the parent comment's reply count
4. THE Comment System SHALL apply the same reputation and toxicity rules to reply deletion as to parent comment deletion
5. WHEN a user deletes a comment that has replies, THE Comment System SHALL handle the deletion according to existing cascade rules

### Requirement 7

**User Story:** As a user, I want reply comments to follow the same content moderation rules, so that conversations remain respectful

#### Acceptance Criteria

1. WHEN a user submits a reply, THE Comment System SHALL analyze the reply content using the same toxicity detection as parent comments
2. WHEN a reply contains intensive toxic content and the user's reputation is below 5.0, THE Comment System SHALL block the reply submission
3. WHEN a toxic reply is submitted, THE Comment System SHALL apply reputation penalties using the existing reputation system
4. THE Comment System SHALL display toxicity warnings for reply comments using the same visual indicators as parent comments
5. WHEN a user's reputation drops below 5.0, THE Comment System SHALL prevent them from posting both parent comments and replies

### Requirement 8

**User Story:** As a moderator, I want the toxicity detection to include common profanity, so that low-level toxic language is properly identified

#### Acceptance Criteria

1. THE Comment System SHALL classify "shit" as a low-level toxicity keyword
2. THE Comment System SHALL classify "worse" as a low-level toxicity keyword
3. WHEN a comment contains low-level toxicity keywords, THE Comment System SHALL assign a toxicity level of "low"
4. THE Comment System SHALL apply the same detection logic to both parent comments and replies
5. WHEN low-level toxic content is detected, THE Comment System SHALL apply a 1.0 point reputation penalty
