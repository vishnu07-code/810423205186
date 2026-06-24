# Stage 1

## Problem
The campus notifications application receives a large number of notifications. Users may miss important notifications because of the volume. The goal is to create a Priority Inbox that always displays the top 10 most important unread notifications.

## Priority Logic
Priority is determined using:
1. **Type Weight**
   - Placement = 3
   - Result = 2
   - Event = 1
2. **Recency**
   - More recent notifications should be shown first.

## Approach
1. Fetch notifications from the Notification API.
2. Filter only unread notifications.
3. Assign a weight based on notification type.
4. Convert notification timestamp into a recency score.
5. Compute final priority score:

   `priority_score = weight * 10^12 + recency_score`

6. Sort notifications by priority score in descending order.
7. Return the top 10 notifications.

## Efficient Top 10 Maintenance
Since new notifications may keep arriving, sorting the full list every time is not efficient.

To maintain the top 10 efficiently:
- Use a **Min Heap** of size 10.
- For each unread notification:
  - Compute its priority score.
  - If heap size is less than 10, push it into the heap.
  - If heap already has 10 items and the new notification has higher priority than the smallest item in the heap, replace it.
- This keeps only the top 10 notifications in memory.

### Time Complexity
- If there are `n` notifications:
  - Filtering + heap maintenance = **O(n log 10)** ≈ **O(n)**

## Why this approach?
- Gives higher importance to critical categories such as placement.
- Among same type notifications, more recent notifications are prioritised.
- Efficient for continuous notification streams.